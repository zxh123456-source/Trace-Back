# 对话相关数据模型
# 功能：定义对话请求和响应的数据结构

from pydantic import BaseModel
from typing import List, Dict, Any, Optional


# === 普通对话接口模型 ===

class NormalChatRequest(BaseModel):
    """普通对话请求模型"""
    user_id: str
    session_id: str
    user_input: str


class NormalChatResponse(BaseModel):
    """普通对话响应模型"""
    response: str
    session_id: str
    mode: str = "normal"
    status: str  # completed / error
    need_confirm_save: bool = False


# === 引导对话接口模型 ===

class GuideChatRequest(BaseModel):
    """引导对话请求模型"""
    user_id: str
    session_id: str
    user_input: str


class GuideChatResponse(BaseModel):
    """引导对话响应模型"""
    response: str
    session_id: str
    mode: str = "guide"
    status: str  # guiding / summarizing / finished / interrupted / abandoned / error
    need_confirm_save: bool
    origin_wrong_text: Optional[str] = None
    knowledge_points: List[Dict[str, Any]] = []
    action_buttons: List[Dict[str, str]] = []  # 操作按钮列表


# === 确认保存错题接口模型 ===

class ConfirmSaveRequest(BaseModel):
    """确认保存错题请求模型"""
    user_id: str
    session_id: str
    confirm: bool
    knowledge_points: Optional[List[Dict[str, Any]]] = None


class ConfirmSaveResponse(BaseModel):
    """确认保存错题响应模型"""
    status: str
    message: str


# === 重置对话接口模型 ===

class ResetChatRequest(BaseModel):
    """重置对话请求模型"""
    session_id: str
    user_id: str


class ResetChatResponse(BaseModel):
    """重置对话响应模型"""
    session_id: str


# === 兼容旧接口模型（保留一段时间）===

class ChatRequest(BaseModel):
    """统一对话请求模型"""
    user_id: str
    session_id: str
    mode: str  # normal / guide
    query: str  # 用户当前提问
    history: Optional[List[Dict[str, Any]]] = None  # 历史对话列表
    cached_knowledge: Optional[Dict[str, Any]] = None  # 知识点缓存（仅引导模式有值）


class ChatResponse(BaseModel):
    """统一对话响应模型"""
    response: str
    session_id: str
    mode: str  # normal / guide
    cached_knowledge: Optional[Dict[str, Any]] = None  # 知识点缓存（仅引导模式首次返回）
