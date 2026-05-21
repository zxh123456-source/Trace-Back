from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from app.api import chat, knowledge
from app.utils.exceptions import AppException, get_error_response
from app.utils.logger import error

app = FastAPI(
    title="TraceBack API",
    description="溯源项目API接口",
    version="1.0.0"
)

# 配置跨域中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源（生产环境建议限制具体域名）
    allow_credentials=True,  # 允许携带凭证
    allow_methods=["*"],  # 允许所有HTTP方法
    allow_headers=["*"],  # 允许所有请求头
)

# 全局异常处理中间件
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    """处理自定义应用异常"""
    return JSONResponse(
        status_code=exc.status_code,
        content=get_error_response(exc)
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """处理请求验证错误（422错误）"""
    error(f"===== 请求验证失败 =====")
    error(f"请求路径: {request.url}")
    error(f"请求方法: {request.method}")
    error(f"验证错误详情: {exc.errors()}")
    try:
        body = await request.body()
        error(f"请求体: {body.decode('utf-8')}")
    except Exception as e:
        error(f"读取请求体失败: {e}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "body": exc.body}
    )

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """处理所有未捕获的异常"""
    return JSONResponse(
        status_code=500,
        content=get_error_response(exc)
    )

# 注册API路由
app.include_router(chat.router, prefix="/api", tags=["chat"])
app.include_router(knowledge.router, prefix="/api", tags=["knowledge"])

@app.get("/")
async def root():
    """根路径"""
    return {"message": "Welcome to TraceBack API"}

@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    print("🚀 启动 TraceBack API 服务...")
    print("📍 服务地址: http://localhost:8000")
    print("📖 API文档: http://localhost:8000/docs")
    print("🔍 交互式文档: http://localhost:8000/redoc")
    print("----------------------------------------")
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
