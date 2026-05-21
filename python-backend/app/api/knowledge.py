# 知识相关API接口
# 功能：实现搜索知识点、获取知识详情、提交私人知识和上传公共知识的接口

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from typing import List, Dict, Any, Optional
import os

# 导入模型
from app.models.knowledge import (
    SearchKnowledgeRequest,
    SearchKnowledgeResponse,
    KnowledgeDetailResponse,
    KnowledgeSubmitResponse,
    AddKnowledgeRequest,
)

# 导入服务
from app.services.rag_service import get_rag_service
from app.services.java_api_service import JavaApiService
from app.utils.logger import info, error

# 创建路由器
router = APIRouter(prefix="/knowledge", tags=["knowledge"])

java_api = JavaApiService()


@router.get("/file-content/{file_id}")
async def get_file_content(file_id: str):
    """提取DOCX/PDF文件内容（由Python后端处理）"""
    try:
        file_info = java_api.get_file_info(file_id)
        if not file_info or file_info.get("code") != 200:
            return JSONResponse(status_code=404, content={"code": -1, "message": "文件不存在", "data": None})

        file_data = file_info.get("data", {})
        file_path = file_data.get("filePath") or file_data.get("file_path")
        file_name = file_data.get("fileName") or file_data.get("file_name")
        file_type = file_data.get("fileType") or file_data.get("file_type")

        if not file_path or not os.path.exists(file_path):
            return JSONResponse(status_code=404, content={"code": -1, "message": "文件路径不存在", "data": None})

        ext = os.path.splitext(file_name)[1].lower() if file_name else ""
        content = ""

        if ext == ".docx":
            import docx2txt
            content = docx2txt.process(file_path)
        elif ext == ".pdf":
            import fitz  # PyMuPDF
            doc = fitz.open(file_path)
            content = "\n".join([page.get_text() for page in doc])
            doc.close()
        else:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()

        return {
            "code": 200,
            "message": "success",
            "data": {
                "file_id": file_id,
                "file_name": file_name,
                "file_type": file_type,
                "content": content,
            }
        }
    except Exception as e:
        error(f"提取文件内容失败: {str(e)}")
        return JSONResponse(status_code=500, content={"code": -1, "message": str(e), "data": None})


# === 搜索知识点 - 同步版本 ===

@router.post("/search", response_model=SearchKnowledgeResponse)
def search_knowledge(request: SearchKnowledgeRequest):
    """
    基于向量搜索相关知识点（自动同时检索私人知识和公共知识）

    Args:
        query: 查询内容
        top_k: 返回结果数量
        user_id: 用户ID（用于筛选自己的私人知识）

    Returns:
        包含查询内容和搜索结果的字典
    """
    rag_service = get_rag_service()

    # 当query为空时，直接按用户权限列出知识
    if not request.query or not request.query.strip():
        results = rag_service.list_knowledge_by_user(
            user_id=request.user_id,
            top_k=request.top_k
        )
    else:
        results = rag_service.search_knowledge(
            query=request.query,
            user_id=request.user_id,
            top_k=request.top_k
        )
    return {
        "query": request.query,
        "results": results
    }


# === 搜索知识点 - 异步版本 ===

@router.post("/search-async", response_model=SearchKnowledgeResponse)
async def search_knowledge_async(request: SearchKnowledgeRequest):
    """
    基于向量搜索相关知识点（异步版本，性能更好）

    Args:
        query: 查询内容
        top_k: 返回结果数量
        user_id: 用户ID（用于筛选自己的私人知识）

    Returns:
        包含查询内容和搜索结果的字典

    Notes:
        - 使用异步编程提高并发性能
        - 当query为空时，使用过滤查询代替向量搜索，确保用户隔离正确
    """
    rag_service = get_rag_service()

    # 当query为空时，直接按用户权限列出知识，避免空向量搜索返回无过滤结果
    if not request.query or not request.query.strip():
        results = await rag_service.list_knowledge_by_user_async(
            user_id=request.user_id,
            top_k=request.top_k
        )
    else:
        results = await rag_service.search_knowledge_async(
            query=request.query,
            user_id=request.user_id,
            top_k=request.top_k
        )
    return {
        "query": request.query,
        "results": results
    }


# === 删除知识 ===

@router.delete("/{knowledge_id}")
async def delete_knowledge(knowledge_id: str):
    """删除指定knowledge_id的所有Milvus记录"""
    try:
        rag = get_rag_service()
        deleted = rag.milvus_service.delete_by_knowledge_id(knowledge_id)
        return {"code": 200, "message": f"删除成功，共删除{deleted}条记录", "data": None}
    except Exception as e:
        error(f"删除知识失败: {str(e)}")
        return JSONResponse(status_code=500, content={"code": -1, "message": f"删除失败: {str(e)}", "data": None})


# === 获取知识详情 - 同步版本 ===

@router.get("/{knowledge_id}", response_model=KnowledgeDetailResponse)
def get_knowledge_detail(knowledge_id: str, user_id: str):
    """
    获取知识点详细信息
    
    Args:
        knowledge_id: 知识点ID
        user_id: 用户ID（用于权限验证）
    
    Returns:
        知识点详细信息
    """
    rag_service = get_rag_service()
    return rag_service.get_knowledge_detail(knowledge_id, user_id)


# === 获取知识详情 - 异步版本 ===

@router.get("/{knowledge_id}/async", response_model=KnowledgeDetailResponse)
async def get_knowledge_detail_async(knowledge_id: str, user_id: str):
    """
    获取知识点详细信息（异步版本，性能更好）
    
    Args:
        knowledge_id: 知识点ID
        user_id: 用户ID（用于权限验证）
    
    Returns:
        知识点详细信息
    
    Notes:
        - 使用异步编程提高并发性能
    """
    rag_service = get_rag_service()
    return await rag_service.get_knowledge_detail_async(knowledge_id, user_id)


# === 提交知识资料 - 同步版本 ===

@router.post("/submit", response_model=KnowledgeSubmitResponse)
def submit_knowledge(request: AddKnowledgeRequest):
    """
    提交知识资料（私人或公共）
    
    Args:
        user_id: 用户ID
        file_path: 文件路径（二选一）
        file_content: 文件内容（二选一）
        title: 知识标题
        source: 知识来源
        is_private: 是否为私人知识
        chapter: 章节（可选）
        difficulty: 难度（可选）
        tags: 标签（可选）
    
    Returns:
        包含知识ID、标题的响应
    """
    rag_service = get_rag_service()
    result = rag_service.add_knowledge(request)
    
    return {
        "knowledge_id": result["knowledge_id"],
        "title": request.title or "未知标题"
    }


# === 提交知识资料 - 异步版本 ===

@router.post("/submit-async", response_model=KnowledgeSubmitResponse)
async def submit_knowledge_async(request: AddKnowledgeRequest):
    """
    提交知识资料（私人或公共，异步版本，性能更好）
    """
    try:
        rag_service = get_rag_service()
        result = await rag_service.add_knowledge_async(request)

        return {
            "knowledge_id": result["knowledge_id"],
            "title": request.title or "未知标题"
        }
    except Exception as e:
        error(f"提交知识失败: {str(e)}")
        return JSONResponse(status_code=500, content={
            "code": -1,
            "message": f"提交失败: {str(e)}",
            "data": None
        })
