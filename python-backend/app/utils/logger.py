import logging
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler

# 日志目录
LOG_DIR = "./logs"
os.makedirs(LOG_DIR, exist_ok=True)

# 日志文件名（使用年月日格式）
LOG_FILE = os.path.join(LOG_DIR, f"rag_{datetime.now().strftime('%Y%m%d')}.log")

# 日志格式
LOG_FORMAT = "%(asctime)s | %(levelname)s | %(filename)s:%(lineno)d | %(message)s"

# 颜色代码
class Colors:
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    RESET = "\033[0m"

# 自定义控制台格式化器
class ColoredFormatter(logging.Formatter):
    def format(self, record):
        log_message = super().format(record)
        if record.levelno >= logging.ERROR:
            return f"{Colors.RED}{log_message}{Colors.RESET}"
        elif record.levelno >= logging.WARNING:
            return f"{Colors.YELLOW}{log_message}{Colors.RESET}"
        elif record.levelno >= logging.INFO:
            return f"{Colors.GREEN}{log_message}{Colors.RESET}"
        else:
            return log_message

# 配置日志
file_handler = RotatingFileHandler(
    LOG_FILE,
    maxBytes=10 * 1024 * 1024,  # 10MB
    backupCount=5,
    encoding="utf-8"
)
file_handler.setFormatter(logging.Formatter(LOG_FORMAT))

console_handler = logging.StreamHandler()
console_handler.setFormatter(ColoredFormatter(LOG_FORMAT))

logging.basicConfig(
    level=logging.INFO,
    handlers=[file_handler, console_handler]
)

# 创建默认日志记录器
logger = logging.getLogger("RAG-Enterprise")

# 便捷函数
def debug(msg, *args, **kwargs):
    """记录DEBUG级别的日志"""
    logger.debug(msg, *args, **kwargs)

def info(msg, *args, **kwargs):
    """记录INFO级别的日志"""
    logger.info(msg, *args, **kwargs)

def warning(msg, *args, **kwargs):
    """记录WARNING级别的日志"""
    logger.warning(msg, *args, **kwargs)

def error(msg, *args, **kwargs):
    """记录ERROR级别的日志"""
    logger.error(msg, *args, **kwargs)

def critical(msg, *args, **kwargs):
    """记录CRITICAL级别的日志"""
    logger.critical(msg, *args, **kwargs)

def exception(msg, *args, **kwargs):
    """记录异常日志"""
    logger.exception(msg, *args, **kwargs)


if __name__ == "__main__":
    """日志工具测试"""
    print("=== 测试日志工具 ===")
    
    # 测试基本日志级别
    debug("这是一条DEBUG级别日志")
    info("这是一条INFO级别日志")
    warning("这是一条WARNING级别日志")
    error("这是一条ERROR级别日志")
    
    # 测试异常日志
    print("\n=== 测试异常日志 ===")
    try:
        1 / 0
    except Exception as e:
        exception("测试异常日志")
    
    print(f"\n测试完成！日志文件: {LOG_FILE}")
