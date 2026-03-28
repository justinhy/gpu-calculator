@echo off
REM GPU Calculator启动脚本 (Windows)

echo.
echo 🎮 启动GPU算力计算工具...
echo.

REM 创建日志目录
if not exist logs mkdir logs
if not exist data mkdir data

REM 检查数据库是否存在
if not exist data\gpus.db (
    echo 📊 初始化数据库...
    cd src
    python -c "from gpu_calculator.database import initialize_database; initialize_database()"
    cd ..
)

REM 启动API服务
echo 🚀 启动API服务 (http://localhost:8000)...
cd src\gpu_calculator\api
start /B python -m uvicorn main:app --host 0.0.0.0 --port 8000 > ..\..\..\logs\api.log 2>&1
set API_PID=%ERRORLEVEL%
cd ..\..\..

REM 等待API启动
echo ⏳ 等待API服务启动...
timeout /t 3 /nobreak >nul

REM 启动Streamlit Web UI
echo 🌐 启动Streamlit Web UI (http://localhost:8501)...
cd src\gpu_calculator\web
start /B streamlit run main.py --server.port 8501 --server.address 0.0.0.0 > ..\..\..\logs\web.log 2>&1
set WEB_PID=%ERRORLEVEL%
cd ..\..\..

echo.
echo 🎉 服务启动完成！
echo.
echo 访问地址：
echo   - Web UI: http://localhost:8501
echo   - API: http://localhost:8000
echo   - API文档: http://localhost:8000/docs
echo.
echo 查看日志：
echo   - API: type logs\api.log
echo   - Web: type logs\web.log
echo.
echo 按任意键退出...
pause >nul
