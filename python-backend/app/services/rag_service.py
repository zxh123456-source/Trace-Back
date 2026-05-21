"""RAG服务模块 - 实现知识检索和管理功能"""
import asyncio
from typing import List, Dict, Any, Optional
from app.utils.text_processing import process_text_content, process_uploaded_file
from app.utils.vector_store import get_milvus_service
from app.utils.logger import logger, info, error, warning
from app.utils.exceptions import RAGServiceException
from app.models.knowledge import AddKnowledgeRequest
from llama_index.core.schema import Document
from langchain_community.retrievers import LlamaIndexRetriever

from app.config.settings import settings
from app.services.java_api_service import JavaApiService


class RAGService:
    """RAG服务"""
    
    def __init__(self):
        """初始化RAG服务"""
        self.milvus_service = get_milvus_service()
        self.langchain_retriever = self._get_langchain_retriever()
        self.java_api_service = JavaApiService()
      
    
    def _get_langchain_retriever(self) -> LlamaIndexRetriever:
        """获取Langchain检索器

        Returns:
            包含检索结果的文档列表
        """
        return self.milvus_service.get_retriever()



    def add_knowledge(self, request: AddKnowledgeRequest) -> Dict[str, Any]:
        """添加知识到知识库

        Args:
            request: 添加知识请求模型

        Returns:
            包含知识ID和处理结果的字典
        """
        try:
            # 调试日志：打印请求对象的所有字段
            info(f"请求对象字段: file_path={request.file_path}, file_id={request.file_id}, title={request.title}, source={request.source}, user_id={request.user_id}, is_private={request.is_private}, chapter={request.chapter}, difficulty={request.difficulty}, tags={request.tags}")
            
            # 根据提供的参数判断处理方式
            if request.file_path:
                # 处理文件路径场景
                info(f"添加知识到知识库: {request.title or '未知标题'}")
                metadata = {
                    "file_path": request.file_path,
                    "title": request.title,
                    "source": request.source,
                    "chapter": request.chapter,
                    "difficulty": request.difficulty,
                    "tags": request.tags,
                    "user_id": request.user_id,
                    "is_private": request.is_private,
                    "page": None
                }
                documents = process_uploaded_file(request.file_path, metadata)
            elif request.file_id:
                # 处理file_id场景 - 从Java后端获取文件信息和内容
                info(f"通过file_id获取文件内容: {request.file_id}")
                
                # 1. 从Java后端获取文件信息
                file_info = self.java_api_service.get_file_info(request.file_id)
                if not file_info or file_info.get("code") != 200:
                    raise RAGServiceException("获取文件信息失败: " + (file_info.get("message") if file_info else "未知错误"))
                
                file_data = file_info.get("data", {})
                # Java后端返回的是驼峰命名，需要正确获取字段
                file_path = file_data.get("filePath") or file_data.get("file_path")
                file_name = file_data.get("fileName") or file_data.get("file_name")
                file_type = file_data.get("fileType") or file_data.get("file_type")
                
                info(f"获取文件信息成功: {file_name}, 路径: {file_path}")
                
                # 2. 构建元数据
                metadata = {
                    "title": request.title or file_name or f"文件_{request.file_id}",
                    "source": request.source or file_name or "未知来源",
                    "user_id": request.user_id,
                    "is_private": request.is_private,
                    "file_id": request.file_id,
                    "file_name": file_name,
                    "file_path": file_path,
                    "chapter": request.chapter,
                    "difficulty": request.difficulty,
                    "tags": request.tags,
                    "page": None
                }
                
                # 3. 如果有文件路径，直接处理文件；否则使用文件内容
                if file_path and file_path.strip():
                    # 尝试直接读取文件（如果文件在共享目录）
                    info(f"尝试直接处理文件: {file_path}")
                    try:
                        documents = process_uploaded_file(file_path, metadata)
                    except Exception as e:
                        warning(f"直接读取文件失败: {str(e)}，尝试通过API获取内容")
                        # 如果直接读取失败，尝试通过API获取内容
                        content_result = self.java_api_service.get_file_content(request.file_id)
                        if content_result and content_result.get("code") == 200:
                            content_data = content_result.get("data", {})
                            file_content = content_data.get("content", "")
                            documents = process_text_content(file_content, metadata)
                        else:
                            raise RAGServiceException("无法获取文件内容")
                else:
                    # 通过API获取文件内容
                    content_result = self.java_api_service.get_file_content(request.file_id)
                    if not content_result or content_result.get("code") != 200:
                        raise RAGServiceException("获取文件内容失败")
                    content_data = content_result.get("data", {})
                    file_content = content_data.get("content", "")
                    documents = process_text_content(file_content, metadata)
                    
            elif request.file_content:
                # 处理文件内容场景
                info(f"处理文件内容: {request.file_id}")
                metadata = {
                    "title": request.title or f"文件_{request.file_id}",
                    "source": request.source or request.file_type,
                    "user_id": request.user_id,
                    "is_private": request.is_private,
                    "file_id": request.file_id,
                    "chapter": request.chapter,
                    "difficulty": request.difficulty,
                    "tags": request.tags,
                    "page": None
                }
                documents = process_text_content(request.file_content, metadata)
            else:
                raise RAGServiceException("缺少必要的参数：file_path、file_id或file_content")

            if not documents:
                warning("处理后的文档为空，跳过添加")
                return {
                    "knowledge_id": None,
                    "status": "failed",
                    "message": "处理后的文档为空"
                }

            # 添加到Milvus
            self.milvus_service.add_documents(documents)

            # 获取知识ID
            knowledge_id = documents[0].metadata.get("knowledge_id", None)

            info(f"知识添加成功，ID: {knowledge_id}")
            return {
                "knowledge_id": knowledge_id,
                "status": "success",
                "processed_chunks": len(documents)
            }

        except RAGServiceException:
            raise
        except Exception as e:
            error(f"添加知识失败: {str(e)}")
            raise RAGServiceException(f"添加知识失败: {str(e)}")

    def search_knowledge(self, query: str, user_id: str, top_k: int = 5, 
                        chapter: Optional[str] = None, difficulty: Optional[str] = None) -> List[Dict[str, Any]]:
        """搜索知识（使用动态过滤检索器）
        
        检索逻辑固定为：
        - 自己的私人知识（user_id匹配且is_private=True）
        - 公共知识（is_private=False）
        
        Args:
            query: 查询内容
            user_id: 用户ID（用于过滤自己的私人知识）
            top_k: 返回结果数量
            chapter: 章节筛选（可选）
            difficulty: 难度筛选（可选）
            
        Returns:
            搜索结果列表
        """
        try:
            info(f"搜索知识: query={query}, user_id={user_id}, top_k={top_k}")
            
            # 构建动态过滤参数
            filter_params = {
                "user_id": user_id,
                "top_k": top_k
            }
            
            # 添加可选过滤条件
            if chapter:
                filter_params["chapter"] = chapter
            if difficulty:
                filter_params["difficulty"] = difficulty
            
            # 执行动态检索（传递 user_id 等过滤参数）
            results = self.langchain_retriever.get_relevant_documents(query, **filter_params)
            
            # 处理检索结果
            processed_results = []
            for doc in results[:top_k]:
                # 兼容LangChain Document格式
                content = doc.page_content
                metadata = doc.metadata
                
                result_item = {
                    "knowledge_id": metadata.get("knowledge_id", metadata.get("id", str(id(doc)))),
                    "title": metadata.get("title", metadata.get("file_name", "未知标题")),
                    "content": content[:500] if len(content) > 500 else content,
                    "chapter": metadata.get("chapter", ""),
                    "difficulty": metadata.get("difficulty", ""),
                    "tags": list(metadata.get("tags", [])),  # 转换为标准Python list，避免Protobuf类型序列化问题
                    "source": metadata.get("source", metadata.get("file_name", "")),  # 如果没有source，使用file_name
                    "file_name": metadata.get("file_name", ""),  # 直接返回file_name字段
                    "is_private": metadata.get("is_private", False),
                    "user_id": metadata.get("user_id", ""),
                    "score": metadata.get("score", 0.0)
                }
                processed_results.append(result_item)
            
            info(f"检索完成，找到 {len(processed_results)} 条相关知识")
            return processed_results
            
        except Exception as e:
            error(f"搜索知识失败: {str(e)}")
            # 返回空列表作为降级处理
            warning("检索失败，返回空列表")
            return []

    def list_knowledge_by_user(self, user_id: str, top_k: int = 20) -> List[Dict[str, Any]]:
        """列出用户可见的知识（不走向量搜索，直接过滤查询）

        用于知识库页面加载全部知识列表（query为空时）。

        Args:
            user_id: 用户ID
            top_k: 返回结果数量

        Returns:
            知识列表
        """
        try:
            info(f"列出用户知识: user_id={user_id}, top_k={top_k}")
            results = self.milvus_service.list_documents(user_id, limit=top_k)
            info(f"列出完成，共 {len(results)} 条知识")
            return results
        except Exception as e:
            error(f"列出用户知识失败: {str(e)}")
            return []

    async def list_knowledge_by_user_async(self, user_id: str, top_k: int = 20) -> List[Dict[str, Any]]:
        """异步列出用户可见的知识"""
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, self.list_knowledge_by_user, user_id, top_k)
        except Exception as e:
            error(f"异步列出用户知识失败: {str(e)}")
            return []

    def get_knowledge_detail(self, knowledge_id: str, user_id: str) -> Dict[str, Any]:
        """获取知识详情

        Args:
            knowledge_id: 知识ID
            user_id: 用户ID

        Returns:
            知识详情
        """
        try:
            info(f"获取知识详情: {knowledge_id}")
            
            # 调用Milvus服务获取知识详情
            detail = self.milvus_service.get_knowledge_detail(knowledge_id, user_id)
            
            if not detail:
                raise RAGServiceException(f"未找到知识详情或无权限访问: {knowledge_id}")
            
            return detail
            
        except RAGServiceException:
            raise
        except Exception as e:
            error(f"获取知识详情失败: {str(e)}")
            raise RAGServiceException(f"获取知识详情失败: {str(e)}")
    
    async def search_knowledge_async(self, query: str, user_id: str, top_k: int = 5, 
                                   chapter: Optional[str] = None, difficulty: Optional[str] = None) -> List[Dict[str, Any]]:
        """异步搜索知识（使用动态过滤检索器）
        
        Args:
            query: 查询内容
            user_id: 用户ID（用于过滤自己的私人知识）
            top_k: 返回结果数量
            chapter: 章节筛选（可选）
            difficulty: 难度筛选（可选）
            
        Returns:
            搜索结果列表
        """
        try:
            info(f"异步搜索知识: query={query}, user_id={user_id}, top_k={top_k}")
            
            # 使用线程池执行同步检索
            loop = asyncio.get_event_loop()
            results = await loop.run_in_executor(
                None,
                self.search_knowledge,
                query,
                user_id,
                top_k,
                chapter,
                difficulty
            )
            
            info(f"异步检索完成，找到 {len(results)} 条相关知识")
            return results
            
        except Exception as e:
            error(f"异步搜索知识失败: {str(e)}")
            warning("异步检索失败，返回空列表")
            return []
    
    async def get_knowledge_detail_async(self, knowledge_id: str, user_id: str) -> Dict[str, Any]:
        """异步获取知识详情
        
        Args:
            knowledge_id: 知识ID
            user_id: 用户ID
            
        Returns:
            知识详情
        """
        try:
            info(f"异步获取知识详情: {knowledge_id}")
            
            # 使用线程池执行同步获取
            loop = asyncio.get_event_loop()
            detail = await loop.run_in_executor(
                None,
                self.get_knowledge_detail,
                knowledge_id,
                user_id
            )
            
            return detail
            
        except RAGServiceException:
            raise
        except Exception as e:
            error(f"异步获取知识详情失败: {str(e)}")
            raise RAGServiceException(f"获取知识详情失败: {str(e)}")
    
    async def add_knowledge_async(self, request: AddKnowledgeRequest) -> Dict[str, Any]:
        """异步添加知识到知识库
        
        Args:
            request: 添加知识请求模型
            
        Returns:
            包含知识ID和处理结果的字典
        """
        try:
            info(f"异步添加知识到知识库: {request.title or '未知标题'}")
            info(f"异步请求对象字段: file_path={request.file_path}, file_id={request.file_id}, title={request.title}, source={request.source}, user_id={request.user_id}, is_private={request.is_private}")
            
            # 使用线程池执行同步添加
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                self.add_knowledge,
                request
            )
            
            info(f"异步知识添加成功，ID: {result.get('knowledge_id')}")
            return result
            
        except RAGServiceException:
            raise
        except Exception as e:
            error(f"异步添加知识失败: {str(e)}")
            raise RAGServiceException(f"添加知识失败: {str(e)}")


# 全局RAG服务实例
rag_service: Optional[RAGService] = None


def get_rag_service() -> RAGService:
    """获取RAG服务实例
    
    Returns:
        RAG服务实例
    """
    global rag_service
    
    if rag_service is None:
        rag_service = RAGService()
    
    return rag_service



# if __name__ == "__main__":
#     # 测试RAG服务
#     import os
#     from pathlib import Path
    
#     # 获取项目根目录的绝对路径
#     project_root = Path(__file__).resolve().parent.parent.parent
#     file_path = project_root / "doc" / "算法设计与分析（第3版）.pdf"
    
#     # 检查文件是否存在
#     if not file_path.exists():
#         print(f"错误：文件不存在: {file_path}")
#         print("请确保文件路径正确，当前工作目录为:", os.getcwd())
#         exit(1)
    
#     rag_service = get_rag_service()
#     request = AddKnowledgeRequest(
#         file_path=str(file_path),
#         user_id="public",
#         is_private=False
#     )                            


#     response = rag_service.add_knowledge(request)
#     print(response)