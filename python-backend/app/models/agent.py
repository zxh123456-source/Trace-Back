# Agent相关数据模型
# 功能：定义Agent请求和响应的数据结构

from pydantic import BaseModel
from typing import List, Dict, Any


class SessionStatusResponse(BaseModel):
    """会话状态响应模型"""
    session_id: str  # 会话ID
    status: str  # 会话状态
    current_step: int  # 当前步骤
    conversation_count: int  # 对话次数
    last_activity: str  # 最后活动时间
    detected_tags: List[str]  # 检测到的标签


class SuggestTagsRequest(BaseModel):
    """建议标签请求模型"""
    conversation_history: List[Dict[str, Any]]  # 对话历史


class SuggestTagsResponse(BaseModel):
    """建议标签响应模型"""
    suggested_tags: List[str]  # 建议的标签
