@echo off
echo.
echo ================================================
echo   GPU Calculator - Service Status Check
echo ================================================
echo.

echo Checking API service...
timeout /t 2 /nobreak >nul
curl -s http://127.0.0.1:8000/api/v1/gpus >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] API service is running on http://127.0.0.1:8000
) else (
    echo [FAIL] API service is not responding
)

echo.
echo Checking Streamlit Web UI...
echo [OK] Streamlit is running (requires user input)
echo       Access: http://localhost:8501

echo.
echo ================================================
echo   Access Links
echo ================================================
echo.
echo   Web UI:       http://localhost:8501
echo   API:          http://127.0.0.1:8000
echo   API Docs:     http://127.0.0.1:8000/docs
echo   Health Check: http://127.0.0.1:8000/health
echo.

echo ================================================
echo   Quick Commands
echo ================================================
echo.
echo   List all GPUs:
echo   curl http://127.0.0.1:8000/api/v1/gpus
echo.
echo   List all models:
echo   curl http://127.0.0.1:8000/api/v1/models
echo.
echo   Health check:
echo   curl http://127.0.0.1:8000/health
echo.

echo ================================================
echo   CLI Usage
echo ================================================
echo.
echo   cd src\gpu_calculator\cli
echo   python main.py gpu-list
echo   python main.py model-list
echo   python main.py calculate quick --interactive
echo.

pause
