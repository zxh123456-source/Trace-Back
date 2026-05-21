@echo off
chcp 65001 >nul
echo ========================================
echo   TraceBack 项目启动脚本
echo ========================================
echo.

:: 1. 启动 MySQL
echo [1/5] 启动 MySQL...
docker start mysql-db >nul 2>&1
if %errorlevel%==0 (
    echo       MySQL 已启动
) else (
    echo       MySQL 启动失败，请检查 Docker
)
timeout /t 3 /nobreak >nul

:: 2. 启动 Milvus
echo [2/5] 启动 Milvus...
cd /d "%~dp0python-backend"
docker compose up -d >nul 2>&1
if %errorlevel%==0 (
    echo       Milvus 已启动
) else (
    echo       Milvus 启动失败，请检查 Docker
)
echo       等待 Milvus 就绪...
timeout /t 15 /nobreak >nul

:: 3. 启动 Java 后端
echo [3/5] 启动 Java 后端 (端口 8081)...
cd /d "%~dp0java-backend\trace-back"
set JAVA_HOME=C:\Program Files\Java\jdk-17
start "TraceBack-Java" cmd /c "mvnw.cmd spring-boot:run -DskipTests"
echo       Java 后端启动中...

:: 4. 启动 Python 后端
echo [4/5] 启动 Python 后端 (端口 8000)...
cd /d "%~dp0python-backend"
start "TraceBack-Python" cmd /c ".venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000"
echo       Python 后端启动中...

:: 5. 启动前端
echo [5/5] 启动前端 (端口 5173)...
cd /d "%~dp0frontend\trace-back"
start "TraceBack-Frontend" cmd /c "npm run dev -- --host 0.0.0.0"
echo       前端启动中...

echo.
echo ========================================
echo   所有服务启动中，请等待约 30 秒
echo   然后访问: http://localhost:5173
echo ========================================
echo.
echo 按任意键打开浏览器...
pause >nul
start http://localhost:5173
