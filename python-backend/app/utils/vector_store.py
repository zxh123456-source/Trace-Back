"""向量存储模块 - Milvus连接实现"""
from typing import List, Dict, Any, Optional, Tuple
from pydantic import BaseModel, Field
from app.config.settings import settings
from app.utils.logger import logger, info, error, warning
from app.utils.exceptions import VectorStoreException, ConnectionException
from llama_index.vector_stores.milvus import MilvusVectorStore
from llama_index.core import StorageContext, VectorStoreIndex, Settings
from llama_index.core.schema import Document
from llama_index.embeddings.dashscope import DashScopeEmbedding
from llama_index.llms.dashscope import DashScope
from pymilvus import (connections, Collection, FieldSchema, CollectionSchema, DataType, utility)
from llama_index.postprocessor.dashscope_rerank import DashScopeRerank  # 引入Rerank模型
from llama_index.core.postprocessor import SentenceEmbeddingOptimizer  # 引入优化器模型
import datetime
import uuid
from app.utils.retriever import create_dynamic_retriever, DynamicLangChainRetriever




class MilvusFieldConfig(BaseModel):
    """Milvus字段配置"""
    model_config = {
        "arbitrary_types_allowed": True
    }
    # 主键字段
    id: FieldSchema = FieldSchema(
        name="id",
        dtype=DataType.VARCHAR,
        max_length=50,
        is_primary=True
    )
    
    # 向量字段（与嵌入模型实际输出维度一致）
    vector: FieldSchema = FieldSchema(
        name="vector",
        dtype=DataType.FLOAT_VECTOR,
        dim=1024
    )
    
    # 文本字段
    text: FieldSchema = FieldSchema(
        name="text",
        dtype=DataType.VARCHAR,
        max_length=15000
    )
    
    # 知识点ID
    knowledge_id: FieldSchema = FieldSchema(
        name="knowledge_id",
        dtype=DataType.VARCHAR,
        max_length=50
    )
    
    # 标题字段
    title: FieldSchema = FieldSchema(
        name="title",
        dtype=DataType.VARCHAR,
        max_length=50
    )
    
    # 章节字段
    chapter: FieldSchema = FieldSchema(
        name="chapter",
        dtype=DataType.VARCHAR,
        max_length=100
    )
    
    # 难度字段
    difficulty: FieldSchema = FieldSchema(
        name="difficulty",
        dtype=DataType.VARCHAR,
        max_length=20
    )
    
    # 标签字段
    tags: FieldSchema = FieldSchema(
        name="tags",
        dtype=DataType.ARRAY,
        element_type=DataType.VARCHAR,
        max_capacity=10,
        max_length=500
    )
    
    # 来源字段
    source: FieldSchema = FieldSchema(
        name="source",
        dtype=DataType.VARCHAR,
        max_length=100
    )
    
    # 文件路径字段
    file_path: FieldSchema = FieldSchema(
        name="file_path",
        dtype=DataType.VARCHAR,
        max_length=500
    )
    
    # 文件ID字段
    file_id: FieldSchema = FieldSchema(
        name="file_id",
        dtype=DataType.VARCHAR,
        max_length=50
    )
    
    # 文件类型字段
    file_type: FieldSchema = FieldSchema(
        name="file_type",
        dtype=DataType.VARCHAR,
        max_length=20
    )
    
    # 页码字段
    page: FieldSchema = FieldSchema(
        name="page",
        dtype=DataType.VARCHAR,
        max_length=20
    )
    
    # 起始页码字段
    start_page: FieldSchema = FieldSchema(
        name="start_page",
        dtype=DataType.INT32
    )
    
    # 结束页码字段
    end_page: FieldSchema = FieldSchema(
        name="end_page",
        dtype=DataType.INT32
    )
    
    # 用户ID字段
    user_id: FieldSchema = FieldSchema(
        name="user_id",
        dtype=DataType.VARCHAR,
        max_length=50
    )
    
    # 私人知识标志
    is_private: FieldSchema = FieldSchema(
        name="is_private",
        dtype=DataType.BOOL
    )
    
    # 创建时间字段
    created_at: FieldSchema = FieldSchema(
        name="created_at",
        dtype=DataType.TIMESTAMPTZ   # 时间戳字段
    )


class MilvusConfig(BaseModel):
    """Milvus配置"""
    host: str = Field(default=settings.MILVUS_HOST, description="Milvus主机地址")
    port: int = Field(default=settings.MILVUS_PORT, description="Milvus端口")
    collection_name: str = Field(default=settings.MILVUS_COLLECTION, description="集合名称")
    index_type: str = Field(default=settings.MILVUS_INDEX_TYPE, description="索引类型")
    metric_type: str = Field(default=settings.MILVUS_METRIC_TYPE, description="度量类型")
    nlist: int = Field(default=settings.MILVUS_NLIST, description="索引参数")
    dimension: int = Field(default=1024, description="向量维度")  # 与嵌入模型实际输出维度一致
    field_config: MilvusFieldConfig = Field(default_factory=MilvusFieldConfig, description="字段配置")


class MilvusVectorStoreService:
    """Milvus向量存储服务"""
    
    def __init__(self):
        """初始化Milvus向量存储服务"""
        self.config = MilvusConfig()
        self.vector_store = None
        self.embed_model = self._get_aliyun_bailian_embedding()  # 嵌入模型
        self.rerank= self._get_rerank_embedding()  # 排序模型
        self.redundant_filter = self._get_redundant_filter()  # 冗余过滤模型
        self._connect_milvus()  # 连接Milvus服务
        self._ensure_collection_exists()
        self.vector_index = self._get_or_create_index()  # 逻辑索引实例

    
    def _connect_milvus(self):
        """连接Milvus服务"""
        try:
            info(f"正在连接Milvus服务: {self.config.host}:{self.config.port}")
            
            # 连接到Milvus
            connections.connect(
                alias="default",
                host=self.config.host,
                port=self.config.port
            )
            
            info("Milvus服务连接成功")
            
        except Exception as e:
            error(f"Milvus服务连接失败: {str(e)}")
            raise ConnectionException(f"Milvus服务连接失败: {str(e)}")
    
    def _ensure_collection_exists(self):
        """确保集合存在"""
        try:
            field_config = self.config.field_config
            
            # 检查集合是否存在
            if not utility.has_collection(self.config.collection_name):
                info(f"创建Milvus集合: {self.config.collection_name}")
                
                # 定义字段列表
                fields = [
                    field_config.id,
                    field_config.vector,
                    field_config.text,
                    field_config.knowledge_id,
                    field_config.title,
                    field_config.chapter,
                    field_config.difficulty,
                    field_config.tags,
                    field_config.source,
                    field_config.page,
                    field_config.user_id,
                    field_config.is_private,
                    field_config.created_at,
                    field_config.file_path,
                    field_config.file_id,
                    field_config.file_type,
                    field_config.start_page,
                    field_config.end_page,
                ]
                
                # 创建集合 schema
                schema = CollectionSchema(
                    fields=fields,
                    description="知识向量集合"
                )
                
                # 创建集合
                collection = Collection(
                    name=self.config.collection_name,
                    schema=schema
                )
                
                # 创建向量索引
                index_params = {
                    "index_type": self.config.index_type,
                    "metric_type": self.config.metric_type,
                    "params": {"nlist": self.config.nlist}
                }
                collection.create_index(
                    field_name=field_config.vector.name,
                    index_params=index_params
                )
                info(f"向量索引创建成功: {field_config.vector.name}")
                
                # 创建标量索引
                self._create_scalar_indexes(collection)
                
                # 加载集合到内存
                collection.load()
                
                info(f"Milvus集合创建成功: {self.config.collection_name}")
            else:
                info(f"Milvus集合已存在: {self.config.collection_name}")
                # 加载集合到内存
                collection = Collection(self.config.collection_name)
                collection.load()
                # 为已存在的集合创建标量索引（如果还没有的话）
                self._create_scalar_indexes(collection)
            
            # 注意：不调用 collection.release()，保持集合在内存中以便后续查询
            # 集合需要保持加载状态才能执行搜索操作
            
            # 创建LlamaIndex的MilvusVectorStore实例
            self.vector_store = MilvusVectorStore(
                uri=f"http://{self.config.host}:{self.config.port}",
                collection_name=self.config.collection_name,
                index_params={
                    "index_type": self.config.index_type,
                    "metric_type": self.config.metric_type,
                    "params": {"nlist": self.config.nlist}
                },
                dim=self.config.dimension,
                id_field=field_config.id.name,  # 主键字段
                vector_field=field_config.vector.name,  # 向量字段
                embedding_field=field_config.vector.name,  # 兼容查询时的向量字段名
                text_field=field_config.text.name,   # 文本字段，用于检索
                # 指定需要返回的元数据字段（LlamaIndex 1.1.0 使用 output_fields 参数）
                output_fields=[
                    field_config.knowledge_id.name,
                    field_config.title.name,
                    field_config.chapter.name,
                    field_config.difficulty.name,
                    field_config.tags.name,
                    field_config.source.name,
                    field_config.page.name,
                    field_config.user_id.name,
                    field_config.is_private.name,
                    field_config.created_at.name
                ],
                overwrite=False   # 不覆盖已存在的集合
            )
            
        except Exception as e:
            error(f"创建Milvus集合失败: {str(e)}")
            raise VectorStoreException(f"创建Milvus集合失败: {str(e)}")
    
    def _create_scalar_indexes(self, collection: Collection):
        """创建标量索引（修复版 ✅）"""
        try:
            scalar_index_params = [
                # 字符串标量：不写index_type，自动创建
                {"field_name": "user_id"},
                {"field_name": "chapter"},
                {"field_name": "difficulty"},
                {"field_name": "source"},
                
                # 特殊类型：必须指定
                {"field_name": "is_private", "index_type": "BOOL"},
                {"field_name": "created_at", "index_type": "RANGE"},
            ]
            
            for param in scalar_index_params:
                field_name = param["field_name"]
                # 检查字段是否存在索引（修复参数传递问题）
                try:
                    if not collection.has_index(field_name=field_name):
                        collection.create_index(**param)
                except Exception as e:
                    warning(f"检查索引失败 {field_name}: {str(e)}")
                    # 直接尝试创建索引，忽略检查
                    collection.create_index(**param)
            
            info("标量索引创建成功")
            
        except Exception as e:
            warning(f"创建标量索引失败: {str(e)}")
            # 标量索引创建失败不影响主功能，继续执行
    
    def _get_or_create_index(self):
        """获取或创建逻辑索引
        
            
        Returns:
            向量索引实例
        """
        try:
            info("创建逻辑索引")
            # 创建存储上下文
            storage_context = StorageContext.from_defaults(vector_store=self.vector_store)
            
            # 创建空索引（后续通过add_documents添加文档）
            vector_index = VectorStoreIndex.from_documents(
                documents=[],
                storage_context=storage_context,
                embed_model=self.embed_model
            )
            info("逻辑索引创建成功")
            return vector_index
            
        except Exception as e:
            error(f"获取或创建逻辑索引失败: {str(e)}")
            raise VectorStoreException(f"获取或创建逻辑索引失败: {str(e)}")


    def _get_aliyun_bailian_embedding(self) -> DashScopeEmbedding:
        """获取阿里云百炼嵌入模型

        Returns:
            DashScopeEmbedding: 阿里云百炼嵌入模型实例
        """
        try:
            info("初始化阿里云百炼嵌入模型")
            embed_model = DashScopeEmbedding(
                model_name=settings.EMBEDDING_MODEL,
                api_key=settings.LLM_API_KEY,
                
        
            )
            info("阿里云百炼嵌入模型初始化成功")
            return embed_model
        except Exception as e:
            error(f"阿里云百炼嵌入模型初始化失败: {str(e)}")
            raise VectorStoreException(f"阿里云百炼嵌入模型初始化失败: {str(e)}")


    def _get_rerank_embedding(self) -> DashScopeRerank:
        """获取重排序模型
        
        Returns:
            DashScopeRerank: 重排序模型实例
        """
        try:
            rerank = DashScopeRerank(
                model=settings.RERANK_MODEL,
                api_key=settings.LLM_API_KEY,
            )
            info(f"重排序模型初始化成功: {settings.RERANK_MODEL}")
            return rerank
        except Exception as e:
            error(f"重排序模型初始化失败: {str(e)}")
            warning("重排序模型不可用，将跳过重排序步骤")
            return None
    
    def _get_redundant_filter(self) -> Optional[SentenceEmbeddingOptimizer]:
        """获取优化器模型（使用阿里云百炼嵌入服务）
        
        Returns:
            SentenceEmbeddingOptimizer: 优化器模型实例，如果初始化失败返回None
        """
        try:
            info("初始化冗余过滤模型（使用阿里云百炼）")
            # 使用阿里云百炼嵌入服务替代本地模型，避免加载慢的问题
            embed_model = DashScopeEmbedding(
                model_name=settings.EMBEDDING_MODEL,
                api_key=settings.LLM_API_KEY,
            )
            
            optimizer = SentenceEmbeddingOptimizer(embed_model=embed_model)
            info("冗余过滤模型初始化成功（使用阿里云百炼）")
            return optimizer
        except Exception as e:
            error(f"冗余过滤模型初始化失败: {str(e)}")
            warning("冗余过滤模型不可用，将跳过去重步骤")
            return None
    
    def add_documents(self, documents: List[Document]):
        """增量添加文档并更新索引（使用原生PyMilvus）
        
        Args:
            documents: 文档列表
            
        Returns:
            向量索引实例
        """
        try:
            info(f"增量添加文档，文档数量: {len(documents)}")
            
            # 使用原生PyMilvus插入文档
            self._insert_documents_raw(documents)
            
            info("文档添加成功，索引已更新")
            return self.vector_index

        except Exception as e:
            error(f"增量添加文档失败: {str(e)}")
            raise VectorStoreException(f"增量添加文档失败: {str(e)}")

    def delete_by_knowledge_id(self, knowledge_id: str) -> int:
        """根据knowledge_id删除Milvus中的所有相关记录"""
        try:
            collection = Collection(self.config.collection_name)
            try:
                if not collection.is_loaded:
                    collection.load()
            except AttributeError:
                collection.load()

            expr = f'knowledge_id == "{knowledge_id}"'
            # 先查询确认有数据
            results = collection.query(expr=expr, output_fields=["id"], limit=1)
            if not results:
                info(f"未找到knowledge_id={knowledge_id}的记录")
                return 0

            collection.delete(expr)
            collection.flush()
            info(f"已删除knowledge_id={knowledge_id}的Milvus记录")
            return len(results)
        except Exception as e:
            error(f"删除Milvus记录失败: {str(e)}")
            raise VectorStoreException(f"删除失败: {str(e)}")

    def _insert_documents_raw(self, documents: List[Document]):
        """使用原生PyMilvus插入文档
        
        直接使用PyMilvus API，完全控制字段存储，避免LlamaIndex自动添加额外字段
        
        Args:
            documents: 文档列表
        """
        try:
            # 确保集合存在
            if not utility.has_collection(self.config.collection_name):
                info(f"集合不存在，正在创建: {self.config.collection_name}")
                self._ensure_collection_exists()
            
            # 连接到集合
            collection = Collection(self.config.collection_name)
            
            # 确保集合已加载到内存（使用try-except处理不同PyMilvus版本）
            try:
                if not collection.is_loaded:
                    info("集合未加载，正在加载...")
                    collection.load()
            except AttributeError:
                # 某些PyMilvus版本没有is_loaded属性，直接调用load()（幂等操作）
                info("直接加载集合...")
                collection.load()
            
            # 准备插入数据
            data_list = []
            
            for doc in documents:
                # 生成唯一ID
                doc_id = str(uuid.uuid4())
                
                # 获取文本内容
                text = doc.text or ""
                
                # 获取元数据
                metadata = doc.metadata or {}
                
                # 生成向量（使用嵌入模型）
                vector = self.embed_model.get_text_embedding(text)
                
                # 调试日志：打印向量长度
                info(f"调试 - 文档ID: {doc_id[:8]}..., 文本长度: {len(text)}, 向量维度: {len(vector)}, 配置维度: {self.config.dimension}")
                
                # 数据类型处理和校验
                # 确保 tags 是列表类型
                tags = metadata.get("tags", [])
                if not isinstance(tags, list):
                    tags = [str(tags)] if tags else []
                
                # 确保 page 是字符串类型
                page = metadata.get("page", "")
                page = str(page) if page else ""
                
                # 确保 start_page 和 end_page 是整数
                start_page = metadata.get("start_page", 0)
                end_page = metadata.get("end_page", 0)
                try:
                    start_page = int(start_page) if start_page else 0
                    end_page = int(end_page) if end_page else 0
                except (ValueError, TypeError):
                    start_page = 0
                    end_page = 0
                
                # 构建数据行（严格按照集合schema字段顺序）
                # 顺序必须与 _ensure_collection_exists 中的 fields 列表完全一致！
                row = [
                    doc_id,                              # 1. id
                    vector,                              # 2. vector
                    text[:5000],                         # 3. text（截断到最大长度）
                    metadata.get("knowledge_id", ""),    # 4. knowledge_id
                    (metadata.get("title", "") or "")[:49],  # 5. title（截断到max_length-1）
                    metadata.get("chapter", ""),         # 6. chapter
                    metadata.get("difficulty", ""),      # 7. difficulty
                    tags,                                # 8. tags（已确保是列表）
                    metadata.get("source", ""),          # 9. source
                    page,                                # 10. page（已确保是字符串）
                    metadata.get("user_id", ""),         # 11. user_id
                    metadata.get("is_private", False),   # 12. is_private
                    metadata.get("created_at", datetime.datetime.now().isoformat()),  # 13. created_at
                    metadata.get("file_path", ""),       # 14. file_path
                    metadata.get("file_id", ""),         # 15. file_id
                    metadata.get("file_type", ""),       # 16. file_type
                    start_page,                          # 17. start_page（已确保是整数）
                    end_page,                            # 18. end_page（已确保是整数）
                ]
                
                data_list.append(row)
            
            # 批量插入
            if data_list:
                info(f"准备插入 {len(data_list)} 条记录")
                
                # PyMilvus insert 方法需要列优先格式
                # 将行优先的 data_list 转换为列优先的 columns
                columns = [
                    [row[0] for row in data_list],   # 1. id
                    [row[1] for row in data_list],   # 2. vector
                    [row[2] for row in data_list],   # 3. text
                    [row[3] for row in data_list],   # 4. knowledge_id
                    [row[4] for row in data_list],   # 5. title
                    [row[5] for row in data_list],   # 6. chapter
                    [row[6] for row in data_list],   # 7. difficulty
                    [row[7] for row in data_list],   # 8. tags
                    [row[8] for row in data_list],   # 9. source
                    [row[9] for row in data_list],   # 10. page
                    [row[10] for row in data_list],  # 11. user_id
                    [row[11] for row in data_list],  # 12. is_private
                    [row[12] for row in data_list],  # 13. created_at
                    [row[13] for row in data_list],  # 14. file_path
                    [row[14] for row in data_list],  # 15. file_id
                    [row[15] for row in data_list],  # 16. file_type
                    [row[16] for row in data_list],  # 17. start_page
                    [row[17] for row in data_list],  # 18. end_page
                ]
                
                insert_result = collection.insert(columns)
                info(f"插入成功，ID列表: {insert_result.primary_keys[:5]}...")
                
                # 刷新到磁盘
                collection.flush()
                info("数据已刷新到磁盘")
            
            # 释放集合
            collection.release()
            
        except Exception as e:
            error(f"原生PyMilvus插入文档失败: {str(e)}")
            raise VectorStoreException(f"原生PyMilvus插入文档失败: {str(e)}")
            

    
    def get_vector_store(self) -> MilvusVectorStore:
        """获取Milvus向量存储实例
        
        Returns:
            Milvus向量存储实例
        """
        if not self.vector_store:
            self._ensure_collection_exists()
        return self.vector_store
    
    def get_vector_index(self):
        """获取逻辑索引实例
        
        Returns:
            向量索引实例
        """
        return self._get_or_create_index()
    
    def create_index(self, documents: List[Document], embed_model=None):
        """创建向量索引
        
        Args:
            documents: 文档列表
            embed_model: 嵌入模型
            
        Returns:
            向量索引实例
        """
        try:
            info(f"创建向量索引，文档数量: {len(documents)}")
            
            # 创建存储上下文
            storage_context = StorageContext.from_defaults(vector_store=self.vector_store)
            
            # 创建索引
            self.vector_index = VectorStoreIndex.from_documents(
                documents=documents,
                storage_context=storage_context,
                embed_model=embed_model
            )
            
            info("向量索引创建成功")
            return self.vector_index
            
        except Exception as e:
            error(f"创建向量索引失败: {str(e)}")
            raise VectorStoreException(f"创建向量索引失败: {str(e)}")
    
    def test_connection(self) -> bool:
        """测试Milvus连接
        
        Returns:
            连接状态
        """
        try:
            # 尝试获取集合信息
            if utility.has_collection(self.config.collection_name):
                collection = Collection(self.config.collection_name)
                stats = collection.num_entities
                collection.release()
                info(f"Milvus连接测试成功，集合包含 {stats} 个实体")
                return True
            else:
                warning("Milvus集合不存在")
                return False
        except Exception as e:
            error(f"Milvus连接测试失败: {str(e)}")
            return False
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """获取集合统计信息
        
        Returns:
            集合统计信息
        """
        try:
            if utility.has_collection(self.config.collection_name):
                collection = Collection(self.config.collection_name)
                collection.load()
                stats = {
                    "collection_name": self.config.collection_name,
                    "num_entities": collection.num_entities,
                    "dimension": self.config.dimension,
                    "index_type": self.config.index_type,
                    "metric_type": self.config.metric_type
                }
                collection.release()
                return stats
            else:
                return {"error": "Collection does not exist"}
        except Exception as e:
            error(f"获取集合统计信息失败: {str(e)}")
            return {"error": str(e)}
    
    def drop_collection(self):
        """删除集合"""
        try:
            if utility.has_collection(self.config.collection_name):
                utility.drop_collection(self.config.collection_name)
                info(f"Milvus集合删除成功: {self.config.collection_name}")
            else:
                warning(f"Milvus集合不存在: {self.config.collection_name}")
        except Exception as e:
            error(f"删除集合失败: {str(e)}")
            raise VectorStoreException(f"删除集合失败: {str(e)}")
    
    def get_retriever(self) -> DynamicLangChainRetriever:
        """获取支持动态过滤的Langchain检索器
        
        Returns:
            支持动态过滤的LangChain检索器实例
        """
        # 确保集合已加载到内存（修复 collection not loaded 错误）
        try:
            collection = Collection(self.config.collection_name)
            try:
                if not collection.is_loaded:
                    info("检索器获取前，集合未加载，正在加载...")
                    collection.load()
            except AttributeError:
                # 某些PyMilvus版本没有is_loaded属性，直接调用load()（幂等操作）
                info("直接加载集合...")
                collection.load()
        except Exception as e:
            warning(f"加载集合失败: {str(e)}")
        
        # 🔥 创建动态检索器（支持动态元数据过滤）
        dynamic_retriever = create_dynamic_retriever(
            index=self.vector_index,
            rerank=self.rerank,
            redundant_filter=self.redundant_filter
        )
        # 使用支持动态过滤的自定义检索器
        lc_retriever = DynamicLangChainRetriever(index=dynamic_retriever)
        return lc_retriever
    
    def list_documents(self, user_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """根据用户权限列出知识文档（不走向量搜索，直接过滤查询）

        逻辑：返回用户的私人知识 + 所有公共知识

        Args:
            user_id: 用户ID
            limit: 最大返回数量

        Returns:
            知识文档列表
        """
        try:
            info(f"列出知识文档: user_id={user_id}, limit={limit}")

            collection = Collection(self.config.collection_name)
            try:
                if not collection.is_loaded:
                    collection.load()
            except AttributeError:
                collection.load()

            # 过滤条件：用户的私人知识 + 所有公共知识
            expr = f"(user_id == '{user_id}' && is_private == true) || (is_private == false)"

            output_fields = [
                "id", "text", "knowledge_id", "title", "chapter",
                "difficulty", "tags", "source", "page", "user_id",
                "is_private", "created_at", "file_id", "file_path",
                "file_type", "start_page", "end_page"
            ]

            results = collection.query(
                expr=expr,
                output_fields=output_fields,
                limit=limit
            )

            documents = []
            if results:
                for result in results:
                    # 处理 created_at 字段
                    created_at = result.get("created_at")
                    if created_at is not None and not isinstance(created_at, str):
                        created_at = created_at.isoformat()

                    doc = {
                        "id": result.get("id"),
                        "knowledge_id": result.get("knowledge_id", ""),
                        "title": result.get("title", ""),
                        "content": result.get("text", "")[:500],
                        "chapter": result.get("chapter", ""),
                        "difficulty": result.get("difficulty", ""),
                        "tags": list(result.get("tags", [])),
                        "source": result.get("source", ""),
                        "page": result.get("page", ""),
                        "user_id": result.get("user_id", ""),
                        "is_private": result.get("is_private", False),
                        "created_at": created_at,
                        "file_id": result.get("file_id", ""),
                        "file_name": result.get("file_path", ""),
                        "score": 1.0
                    }
                    documents.append(doc)

            info(f"列出知识文档完成，共 {len(documents)} 条")
            return documents

        except Exception as e:
            error(f"列出知识文档失败: {str(e)}")
            return []

    def get_knowledge_detail(self, knowledge_id: str, user_id: str) -> Optional[Dict[str, Any]]:
        """根据knowledge_id获取知识详情
        
        权限逻辑：
        - 用户可以查看自己的私人知识（user_id匹配且is_private=True）
        - 用户可以查看公共知识（is_private=False）
        
        Args:
            knowledge_id: 知识ID
            user_id: 用户ID（用于权限验证）
            
        Returns:
            知识详情字典，如果不存在或无权限则返回None
        """
        try:
            info(f"根据knowledge_id查询知识详情: {knowledge_id}, user_id={user_id}")
            
            # 获取集合
            collection = Collection(self.config.collection_name)
            collection.load()
            
            # 构建查询表达式：匹配knowledge_id，且（是公共知识或属于当前用户）
            expr = f"knowledge_id == '{knowledge_id}' && (is_private == false || user_id == '{user_id}')"
            
            # 查询字段
            output_fields = [
                "id", "text", "knowledge_id", "title", "chapter", 
                "difficulty", "tags", "source", "page", "user_id", 
                "is_private", "created_at"
            ]
            
            # 执行查询
            results = collection.query(
                expr=expr,
                output_fields=output_fields,
                limit=1
            )
            
            collection.release()
            
            if not results:
                warning(f"未找到知识详情或无权限访问: {knowledge_id}")
                return None
            
            # 处理结果
            result = results[0]
            
            # 处理 created_at 字段，确保转换为字符串格式
            created_at = result.get("created_at")
            if created_at is not None and not isinstance(created_at, str):
                # 如果是 datetime 对象，转换为 ISO 格式字符串
                created_at = created_at.isoformat()
            
            # 处理 page 字段，转换为整数或 None
            page_value = result.get("page")
            if page_value and page_value.strip():
                try:
                    page_value = int(page_value)
                except (ValueError, TypeError):
                    page_value = None
            else:
                page_value = None
            
            detail = {
                "id": result.get("id"),
                "knowledge_id": result.get("knowledge_id"),
                "title": result.get("title", ""),
                "content": result.get("text", ""),
                "chapter": result.get("chapter", ""),
                "difficulty": result.get("difficulty", ""),
                "tags": result.get("tags", []),
                "source": result.get("source", ""),
                "page": page_value,
                "user_id": result.get("user_id"),
                "is_private": result.get("is_private", False),
                "created_at": created_at
            }
            
            info(f"成功获取知识详情: {knowledge_id}")
            return detail
            
        except Exception as e:
            error(f"获取知识详情失败: {str(e)}")
            return None
        


        

# 全局Milvus向量存储服务实例
milvus_service: Optional[MilvusVectorStoreService] = None


def get_milvus_service() -> MilvusVectorStoreService:
    """获取Milvus向量存储服务实例
    
    Returns:
        Milvus向量存储服务实例
    """
    global milvus_service
    
    if milvus_service is None:
        milvus_service = MilvusVectorStoreService()
    
    return milvus_service


def test_milvus_connection() -> bool:
    """测试Milvus连接
    
    Returns:
        连接状态
    """
    service = get_milvus_service()
    return service.test_connection()