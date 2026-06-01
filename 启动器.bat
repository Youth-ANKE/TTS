@echo off
chcp 65001 >nul
title MiMo有声书生成器

echo ====================================
echo   🎧 MiMo有声书生成器 v2.1
echo   基于小米MiMo语音合成API
echo ====================================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 错误：未检测到Python！
    echo.
    echo 请先安装Python：
    echo   1. 访问 https://www.python.org/downloads/
    echo   2. 下载并安装Python 3.8或更高版本
    echo   3. 安装时勾选 "Add Python to PATH"
    echo.
    pause
    exit /b 1
)

echo ✅ Python已安装
python --version

REM 检查是否在虚拟环境中
if defined VIRTUAL_ENV (
    echo ✅ 已激活虚拟环境
) else (
    echo ⚠️  未检测到虚拟环境
    REM 尝试激活本地虚拟环境
    if exist ".venv\Scripts\activate.bat" (
        echo 🔄 正在激活虚拟环境...
        call ".venv\Scripts\activate.bat"
        echo ✅ 虚拟环境已激活
    )
)

REM 检查依赖是否安装
echo.
echo 🔍 检查依赖...
pip show openai >nul 2>&1
if errorlevel 1 (
    echo ⚠️  依赖未安装，正在安装...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ❌ 依赖安装失败！
        pause
        exit /b 1
    )
    echo ✅ 依赖安装完成
) else (
    echo ✅ 依赖已安装
)

REM 检查是否有.env文件
if exist ".env" (
    echo ✅ 检测到.env配置文件
) else (
    echo ⚠️  未检测到.env文件，将使用环境变量或手动配置
)

echo.
echo ====================================
echo   选择启动方式：
echo.
echo   [1] 启动Web界面（推荐）
echo   [2] 启动命令行界面
echo   [3] 运行测试
echo   [4] 安装依赖
echo   [0] 退出
echo ====================================
echo.

set /p choice="请选择 (0-4): "

if "%choice%"=="1" (
    echo.
    echo ====================================
    echo   🌐 正在启动Web界面...
    echo   请在浏览器中打开:
    echo   http://localhost:7860
    echo ====================================
    echo.
    python run_web_ui.py
    goto end
)

if "%choice%"=="2" (
    echo.
    echo ====================================
    echo   💻 启动命令行界面
    echo   输入 'python mimo.py --help' 查看帮助
    echo ====================================
    echo.
    python mimo.py --help
    echo.
    echo 按任意键开始交互式使用...
    pause >nul
    cmd /k
    goto end
)

if "%choice%"=="3" (
    echo.
    echo ====================================
    echo   🧪 运行测试...
    echo ====================================
    echo.
    if exist "tests.py" (
        python tests.py
    ) else (
        echo ❌ 测试文件不存在
    )
    pause
    goto end
)

if "%choice%"=="4" (
    echo.
    echo ====================================
    echo   📦 安装依赖...
    echo ====================================
    echo.
    pip install -r requirements.txt --upgrade
    echo.
    echo ✅ 依赖安装完成
    pause
    goto end
)

if "%choice%"=="0" (
    echo.
    echo 再见！👋
    timeout /t 1 >nul
    exit /b 0
)

echo ❌ 无效选择
pause
goto end

:end
echo.
