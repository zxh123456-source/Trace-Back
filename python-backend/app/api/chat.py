# 对话相关API接口
# 功能：实现发送消息和重置对话的接口

from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from typing import List, Dict, Any, Optional, AsyncGenerator

# 导入数据模型
from app.models.chat import ChatRequest, ChatResponse

# 导入Agent服务
from app.services.agent_service import get_agent_service

# 创建路由器
router = APIRouter(prefix="/chat", tags=["chat"])


# === 统一聊天接口 ===
@router.post("/send", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    """统一聊天接口
    
    Args:
        user_id: 用户ID
        session_id: 会话ID
        mode: 模式 (normal/guide)
        query: 用户当前提问
        history: 历史对话列表 (可选)
        cached_knowledge: 知识点缓存 (仅引导模式，可选)
    
    Returns:
        包含响应内容、会话ID、模式、知识点缓存的响应
    """
    agent_service = get_agent_service()
    
    result = await agent_service.chat(
        user_id=request.user_id,
        session_id=request.session_id,
        mode=request.mode,
        query=request.query,
        history=request.history,
        cached_knowledge=request.cached_knowledge
    )
    
    return ChatResponse(**result)


# === 流式聊天接口 ===
@router.post("/stream")
async def chat_stream_endpoint(request: ChatRequest):
    """流式聊天接口
    
    Args:
        user_id: 用户ID
        session_id: 会话ID
        mode: 模式 (normal/guide)
        query: 用户当前提问
        history: 历史对话列表 (可选)
        cached_knowledge: 知识点缓存 (仅引导模式，可选)
    
    Returns:
        SSE流式响应
    """
    # 添加调试日志
    from app.utils.logger import info, error
    info(f"===== 收到流式请求 =====")
    info(f"user_id: {request.user_id}")
    info(f"session_id: {request.session_id}")
    info(f"mode: {request.mode}")
    info(f"query: {request.query[:50]}...")
    info(f"history长度: {len(request.history) if request.history else 0}")
    info(f"cached_knowledge类型: {type(request.cached_knowledge).__name__}")
    info(f"cached_knowledge值: {request.cached_knowledge}")
    if request.cached_knowledge:
        info(f"cached_knowledge键: {list(request.cached_knowledge.keys())}")
    
    agent_service = get_agent_service()
    
    async def sse_generator() -> AsyncGenerator[str, None]:
        try:
            async for chunk in agent_service.chat_stream(
                user_id=request.user_id,
                session_id=request.session_id,
                mode=request.mode,
                query=request.query,
                history=request.history,
                cached_knowledge=request.cached_knowledge
            ):
                if chunk['type'] == 'message':
                    yield f"event: message\ndata:{chunk['data']}\n\n"
                elif chunk['type'] == 'end':
                    import json
                    end_data = {}
                    if 'cached_knowledge' in chunk:
                        end_data['cached_knowledge'] = chunk['cached_knowledge']
                    yield f"event: end\ndata:{json.dumps(end_data)}\n\n"
                elif chunk['type'] == 'error':
                    yield f"event: error\ndata:{chunk['data']}\n\n"
        except Exception as e:
            yield f"event: error\ndata:{str(e)}\n\n"
    
    return StreamingResponse(sse_generator(), media_type="text/event-stream")
