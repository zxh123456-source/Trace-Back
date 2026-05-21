from pydantic_settings import BaseSettings
from typing import Optional, List
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("DASHSCOPE_API_KEY")

# 项目根目录（基于当前文件位置：app/config/settings.py → 向上3级到项目根目录）
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

class Settings(BaseSettings):
    """应用配置类"""
    # 应用基本配置
    APP_NAME: str = "RAG-Enterprise"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = "development"  # development, production, testing
    DEBUG: bool = True
    
    # API配置
    API_V1_STR: str = "/api/v1"
    API_KEY: Optional[str] = None
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///./rag.db"
    MYSQL_HOST: str = "localhost"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = "password"
    MYSQL_DATABASE: str = "traceback"
    
    # LLM服务配置
    LLM_API_KEY: str = api_key

    
    LLM_MODEL: str = "qwen3-max"
    LLM_API_URL: str = "https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
    LLM_MAX_TOKENS: int = 2048
    LLM_TEMPERATURE: float = 0.7
    LLM_TIMEOUT: int = 30  # 秒
    LLM_RETRY_COUNT: int = 3
    
    # 向量数据库配置
    VECTOR_STORE_TYPE: str = "milvus"  
    MILVUS_HOST: str = "localhost"
    MILVUS_PORT: int = 19530
    MILVUS_COLLECTION: str = "knowledge_vectors"
    MILVUS_INDEX_TYPE: str = "IVF_FLAT"
    MILVUS_METRIC_TYPE: str = "IP"
    MILVUS_NLIST: int = 128
    
    # MinIO配置（用于Milvus对象存储）
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET_NAME: str = "competition"
    MINIO_ROOT_PATH: str = "milvus/"
    
    # 嵌入模型配置
    EMBEDDING_MODEL: str = "text-embedding-v4"
    EMBEDDING_DIM: int = 768
    EMBEDDING_BATCH_SIZE: int = 32

    # 重排序模型配置
    RERANK_MODEL: str = "gte-rerank-v2"
    
    # 知识管理配置
    KNOWLEDGE_CHUNK_SIZE: int = 300
    KNOWLEDGE_CHUNK_OVERLAP: int = 50
    KNOWLEDGE_SIMILARITY_THRESHOLD: float = 0.1
    
    # 文件上传配置（使用项目根目录的绝对路径）
    UPLOAD_DIR: str = str(PROJECT_ROOT / "uploads")
    ALLOWED_FILE_TYPES: List[str] = [
        "txt", "md", "docx", "pdf",
    ]
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    MAX_USER_UPLOAD_SIZE: int = 100 * 1024 * 1024  # 100MB
    
    # 安全配置
    SECRET_KEY: str = "your-secret-key-here"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    PASSWORD_HASH_ALGORITHM: str = "bcrypt"
    CORS_ORIGINS: List[str] = ["*"]
    
    # 会话管理配置
    SESSION_EXPIRE_HOURS: int = 24
    MAX_SESSION_MESSAGES: int = 100
    
    # 速率限制配置
    RATE_LIMIT_PER_MINUTE: int = 60
    RATE_LIMIT_PER_HOUR: int = 1000
    
    # 日志配置
    LOG_LEVEL: str = "INFO"
    LOG_DIR: str = "./logs"
    
    # API网关配置
    API_GATEWAY_URL: Optional[str] = None
    
    # 监控配置
    ENABLE_METRICS: bool = False
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


# 创建配置实例
settings = Settings()

# 确保目录存在
Path(settings.LOG_DIR).mkdir(exist_ok=True)
Path(settings.UPLOAD_DIR).mkdir(exist_ok=True)
