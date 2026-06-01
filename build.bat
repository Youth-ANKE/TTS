@echo off
chcp 65001 >nul
title 打包 MiMo有声书生成器

echo ====================================
echo   📦 打包 MiMo有声书生成器
echo ====================================
echo.

REM 检查是否安装了PyInstaller
pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo ⚠️  PyInstaller未安装，正在安装...
    pip install pyinstaller
    if errorlevel 1 (
        echo ❌ PyInstaller安装失败！
        pause
        exit /b 1
    )
)

echo.
echo 🔧 正在打包...
echo.

pyinstaller --onefile --name "mimo-audiobook" mimo.py

if errorlevel 1 (
    echo ❌ 打包失败！
    pause
    exit /b 1
)

echo.
echo ====================================
echo   ✅ 打包完成！
echo ====================================
echo.
echo 输出目录: dist\
echo.
dir /b dist
echo.
pause
