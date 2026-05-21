# 自定义异常类
from fastapi import HTTPException, status
from datetime import datetime
from typing import Optional


class AppException(Exception):
    """基础应用异常"""
    def __init__(self, message: str, code: str = "APP_ERROR", status_code: int = 500):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code


class RAGServiceException(AppException):
    """RAG服务异常"""
    def __init__(self, message: str):
        super().__init__(message, code="RAG_ERROR", status_code=500)


class VectorStoreException(AppException):
    """向量存储异常"""
    def __init__(self, message: str):
        super().__init__(message, code="VECTOR_STORE_ERROR", status_code=500)


class ConnectionException(AppException):
    """连接异常"""
    def __init__(self, message: str):
        super().__init__(message, code="CONNECTION_ERROR", status_code=503)


class LLMServiceException(AppException):
    """LLM服务异常"""
    def __init__(self, message: str):
        super().__init__(message, code="LLM_ERROR", status_code=500)


class JavaApiException(AppException):
    """Java API异常"""
    def __init__(self, message: str):
        super().__init__(message, code="JAVA_API_ERROR", status_code=500)


class ValidationException(AppException):
    """参数验证异常"""
    def __init__(self, message: str):
        super().__init__(message, code="VALIDATION_ERROR", status_code=400)


class ModeSwitchException(AppException):
    """模式切换异常"""
    def __init__(self, message: str):
        super().__init__(message, code="MODE_SWITCH_ERROR", status_code=400)


class TextProcessingException(AppException):
    """文本处理异常"""
    def __init__(self, message: str):
        super().__init__(message, code="TEXT_PROCESSING_ERROR", status_code=500)


def get_error_response(exception: Exception, request_id: Optional[str] = None) -> dict:
    """获取统一的错误响应格式"""
    if isinstance(exception, AppException):
        return {
            "code": exception.code,
            "message": exception.message,
            "timestamp": datetime.now().isoformat(),
            "request_id": request_id
        }
    elif isinstance(exception, HTTPException):
        return {
            "code": f"HTTP_{exception.status_code}",
            "message": exception.detail,
            "timestamp": datetime.now().isoformat(),
            "request_id": request_id
        }
    else:
        return {
            "code": "INTERNAL_ERROR",
            "message": str(exception),
            "timestamp": datetime.now().isoformat(),
            "request_id": request_id
        }
