# 知识相关数据模型
# 功能：定义知识请求和响应的数据结构

from pydantic import BaseModel
from typing import List, Dict, Any, Optional


class SearchKnowledgeRequest(BaseModel):
    """搜索知识请求模型"""
    query: str  # 查询内容
    top_k: Optional[int] = 5  # 返回结果数量
    user_id: str  # 用户ID（用于筛选自己的私人知识）


class SearchKnowledgeResponse(BaseModel):
    """搜索知识响应模型"""
    query: str  # 查询内容
    results: List[Dict[str, Any]]  # 搜索结果


class KnowledgeDetailResponse(BaseModel):
    """知识详情响应模型"""
    knowledge_id: str  # 知识ID
    title: str  # 知识标题
    content: str  # 知识内容
    chapter: Optional[str] = None  # 章节
    difficulty: Optional[str] = None  # 难度
    tags: Optional[List[str]] = None  # 标签
    source: str  # 来源
    page: Optional[int] = None  # 页码
    user_id: Optional[str] = None  # 用户ID
    is_private: bool  # 是否私有
    created_at: str  # 创建时间


class AddKnowledgeRequest(BaseModel):
    """添加知识请求模型"""
    # 通用字段
    user_id: str
    is_private: bool
    
    # 文件路径场景
    file_path: Optional[str] = None
    title: Optional[str] = None
    source: Optional[str] = None
    chapter: Optional[str] = None
    difficulty: Optional[str] = None
    tags: Optional[List[str]] = None
    
    # 文件内容场景
    file_id: Optional[str] = None
    file_content: Optional[str] = None
    file_type: Optional[str] = None


class KnowledgeSubmitResponse(BaseModel):
    """知识提交响应模型"""
    knowledge_id: str  # 知识ID
    title: str  # 知识标题
