"""检索器模块 - 实现动态元数据过滤的企业检索器"""
from typing import List, Dict, Any, Optional, Tuple
from app.utils.logger import logger, info, error, warning
from app.utils.exceptions import VectorStoreException
from llama_index.core.retrievers import BaseRetriever as LlamaIndexBaseRetriever
from langchain_core.documents import Document


class DynamicEnterpriseRetriever(LlamaIndexBaseRetriever):
    """
    支持动态元数据过滤的企业级检索器
    
    核心特性：
    - 支持动态权限过滤（用户私有知识 + 公共知识）
    - 支持章节、难度等元数据筛选
    - 支持重排序和去重
    """
    
    def __init__(self, index, rerank=None, redundant_filter=None):
        """
        初始化动态企业检索器
        
        Args:
            index: LlamaIndex 向量索引实例
            rerank: 重排序模型实例（可选）
            redundant_filter: 冗余过滤模型实例（可选）
        """
        self.index = index
        self.rerank = rerank
        self.redundant_filter = redundant_filter
        super().__init__()

    def retrieve(self, query: str, **kwargs) -> List:
        """
        公开检索接口，支持动态过滤参数
        
        Args:
            query: 查询字符串
            **kwargs: 动态过滤参数
                - user_id: 用户ID（用于权限过滤）
                - chapter: 章节筛选
                - difficulty: 难度筛选
                - top_k: 返回结果数量（默认5）
        
        Returns:
            检索结果节点列表
        """
        return self._retrieve(query, **kwargs)

    def _retrieve(self, query: str, **kwargs) -> List:
        """
        内部检索实现（主流程）
        
        Args:
            query: 查询字符串
            **kwargs: 动态过滤参数
        
        Returns:
            检索结果节点列表
        """
        try:
            # 1. 提取动态过滤参数
            user_id = kwargs.get('user_id', '')
            chapter = kwargs.get('chapter', '')
            difficulty = kwargs.get('difficulty', '')
            top_k = kwargs.get('top_k', 5)

            # 2. 构建访问权限过滤条件
            access_expr = self._build_access_filter(user_id)
            
            # 3. 构建额外筛选条件（章节、难度）
            extra_expr_list = self._build_extra_filters(chapter, difficulty)
            
            # 4. 组合最终过滤条件
            expr_filters = self._combine_filters(access_expr, extra_expr_list)

            # 5. 执行向量检索
            results = self._vector_retrieve(query, expr_filters, top_k)
            
            # 6. 后处理（重排序 + 去重）
            results = self._postprocess(results, query)
            
            return results
        except Exception as e:
            error(f"检索流程异常: {str(e)}")
            return []

    def _build_access_filter(self, user_id: str) -> str:
        """
        构建访问权限过滤条件
        
        逻辑：用户可以访问自己的私人知识 + 所有公共知识
        
        Args:
            user_id: 用户ID
        
        Returns:
            str: Milvus查询表达式字符串
        """
        return f"(user_id == '{user_id}' || is_private == false)"

    def _build_extra_filters(self, chapter: str, difficulty: str) -> List[str]:
        """
        构建额外筛选条件
        
        Args:
            chapter: 章节名称
            difficulty: 难度等级
        
        Returns:
            List[str]: 字符串表达式列表
        """
        expr_list = []
        
        if chapter:
            expr_list.append(f"chapter == '{chapter}'")
        
        if difficulty:
            expr_list.append(f"difficulty == '{difficulty}'")
        
        return expr_list

    def _combine_filters(self, access_expr: str, extra_expr_list: List[str]) -> str:
        """
        组合所有过滤条件
        
        Args:
            access_expr: 访问权限表达式字符串
            extra_expr_list: 额外表达式列表
        
        Returns:
            str: 组合后的表达式
        """
        if extra_expr_list:
            return f"{access_expr} && {' && '.join(extra_expr_list)}"
        return access_expr

    def _vector_retrieve(self, query: str, expr_filters: str, top_k: int) -> List:
        """
        执行向量检索
        
        Args:
            query: 查询字符串
            expr_filters: Milvus 查询表达式
            top_k: 返回结果数量
        
        Returns:
            检索结果节点列表
        """
        try:
            if self.index is None:
                error("索引对象为空")
                return []
            
            # 创建向量检索器
            vector_ret = self.index.as_retriever(
                expr=expr_filters, 
                similarity_top_k=top_k
            )
            
            if vector_ret is None:
                error("向量检索器创建失败")
                return []
            
            # 执行检索
            results = vector_ret.retrieve(query)
            
            if results is None:
                return []
            
            # 打印检索到的知识内容
            if results:
                info(f"=== 检索到 {len(results)} 条知识 ===")
                for i, node in enumerate(results):
                    # 获取内容
                    content = str(node)
                    if hasattr(node, 'get_content'):
                        content = node.get_content()
                    elif hasattr(node, 'text'):
                        content = node.text
                    
                    # 获取分数
                    score = getattr(node, 'score', 'N/A')
                    
                    # 获取元数据（NodeWithScore 的元数据在内部 node 对象中）
                    metadata = {}
                    
                    # 1. 检查是否是 NodeWithScore 包装类
                    inner_node = getattr(node, 'node', None)
                    if inner_node:
                        # 从内部节点获取元数据
                        inner_metadata = getattr(inner_node, 'metadata', {})
                        if isinstance(inner_metadata, dict):
                            metadata.update(inner_metadata)
                    
                    # 2. 也检查当前节点的 metadata（兼容其他节点类型）
                    current_metadata = getattr(node, 'metadata', {})
                    if isinstance(current_metadata, dict) and current_metadata:
                        metadata.update(current_metadata)
                    
                    info(f"知识 {i+1}: score={score:.4f}, metadata={metadata}")
                    info(f"内容预览: {content[:100]}...")
                info("=== 知识列表结束 ===")
            
            return results
            
        except Exception as e:
            error(f"向量检索失败: {str(e)}")
            return []

    def _postprocess(self, nodes: List, query: str) -> List:
        """
        后处理：重排序 + 去重
        
        Args:
            nodes: 检索结果节点列表
            query: 查询字符串
        
        Returns:
            处理后的节点列表
        """
        # 重排序
        if self.rerank:
            try:
                nodes = self.rerank.postprocess_nodes(nodes, query_str=query)
            except Exception as e:
                warning(f"重排序失败，跳过重排序: {str(e)}")
        
        # 去重
        if self.redundant_filter:
            try:
                nodes = self.redundant_filter.postprocess_nodes(nodes)
            except Exception as e:
                warning(f"去重失败，跳过去重: {str(e)}")
        
        return nodes


def create_dynamic_retriever(index, rerank=None, redundant_filter=None) -> DynamicEnterpriseRetriever:
    """创建动态企业检索器
    
    Args:
        index: 向量索引实例
        rerank: 重排序模型实例
        redundant_filter: 冗余过滤模型实例
    
    Returns:
        DynamicEnterpriseRetriever: 动态企业检索器实例
    """
    try:
        retriever = DynamicEnterpriseRetriever(
            index=index,
            rerank=rerank,
            redundant_filter=redundant_filter
        )
        return retriever
    except Exception as e:
        error(f"创建动态企业检索器失败: {str(e)}")
        raise VectorStoreException(f"创建动态企业检索器失败: {str(e)}")


class DynamicLangChainRetriever:
    """
    将自定义检索器适配为 LangChain 检索器（使用组合模式）
    
    核心功能：
    - 接收 LangChain 检索请求
    - 调用内部检索器执行检索
    - 将结果转换为 LangChain Document 格式
    """
    
    def __init__(self, index: DynamicEnterpriseRetriever):
        """
        初始化 LangChain 适配器
        
        Args:
            index: 自定义检索器实例（如 DynamicEnterpriseRetriever）
        """
        self._index = index
    
    def get_relevant_documents(self, query: str, **kwargs) -> List[Document]:
        """
        获取相关文档（LangChain 检索器标准接口）
        
        Args:
            query: 查询字符串
            **kwargs: 动态过滤参数
            
        Returns:
            LangChain Document 列表
        """
        try:
            if self._index is None:
                error("内部检索器为空")
                return []
            
            # 调用内部检索器
            results = self._index.retrieve(query, **kwargs)
            
            if results is None:
                return []
            
            # 转换为 LangChain Document 格式
            docs = self._convert_to_langchain_docs(results)
            
            info(f"检索完成，找到 {len(docs)} 条相关知识")
            return docs
            
        except Exception as e:
            error(f"动态检索失败: {str(e)}")
            return []
    
    async def aget_relevant_documents(self, query: str, **kwargs) -> List[Document]:
        """
        异步获取相关文档（LangChain 检索器标准接口）
        
        Args:
            query: 查询字符串
            **kwargs: 动态过滤参数
            
        Returns:
            LangChain Document 列表
        """
        return self.get_relevant_documents(query, **kwargs)

    def _convert_to_langchain_docs(self, nodes: List) -> List[Document]:
        """
        将 LlamaIndex 节点转换为 LangChain Document
        
        Args:
            nodes: LlamaIndex 节点列表
        
        Returns:
            LangChain Document 列表
        """
        docs = []
        
        for node in nodes:
            # 获取内容（兼容不同节点类型）
            content = str(node)
            if hasattr(node, 'get_content'):
                content = node.get_content()
            elif hasattr(node, 'text'):
                content = node.text
            
            # 获取元数据（从多个来源）
            metadata = {}
            
            # 1. 检查是否是 NodeWithScore 包装类，从内部 node 获取元数据
            inner_node = getattr(node, 'node', None)
            if inner_node:
                if hasattr(inner_node, 'metadata') and inner_node.metadata:
                    if isinstance(inner_node.metadata, dict):
                        metadata.update(inner_node.metadata)
            
            # 2. 从当前节点的 metadata 属性获取（兼容其他节点类型）
            if hasattr(node, 'metadata') and node.metadata:
                if isinstance(node.metadata, dict):
                    metadata.update(node.metadata)
            
            # 3. 添加 score
            if hasattr(node, 'score'):
                metadata['score'] = node.score
            
            # 创建 LangChain Document
            doc = Document(
                page_content=content,
                metadata=metadata
            )
            docs.append(doc)
        
        return docs
