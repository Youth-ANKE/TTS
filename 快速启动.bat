@echo off
chcp 65001 >nul
title MiMo有声书生成器 - 快速启动

echo ====================================
echo   🎧 MiMo有声书生成器 - 快速启动
echo ====================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：未检测到Python！
    echo.
    pause
    exit /b 1
)

REM 尝试激活虚拟环境
if exist ".venv\Scripts\activate.bat" (
    call ".venv\Scripts\activate.bat"
)

echo 🚀 正在启动Web界面...
echo.
echo 请在浏览器中打开:
echo   http://localhost:7860
echo.
echo 按 Ctrl+C 停止服务
echo.

python run_web_ui.py

pause
