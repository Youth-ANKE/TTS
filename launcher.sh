#!/bin/bash

echo "===================================="
echo "  🎧 MiMo有声书生成器 v2.1"
echo "===================================="
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null && ! command -v python &> /dev/null; then
    echo "❌ 错误：未检测到Python！"
    echo ""
    exit 1
fi

if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
else
    PYTHON_CMD=python
fi

echo "✅ Python已安装"
$PYTHON_CMD --version

# 尝试激活虚拟环境
if [ -d ".venv" ]; then
    if [ -f ".venv/bin/activate" ]; then
        echo "🔄 正在激活虚拟环境..."
        source ".venv/bin/activate"
        echo "✅ 虚拟环境已激活"
    fi
fi

# 检查依赖是否安装
echo ""
echo "🔍 检查依赖..."
if ! pip show openai &> /dev/null; then
    echo "⚠️  依赖未安装，正在安装..."
    pip install -r requirements.txt
fi

echo ""
echo "===================================="
echo "  选择启动方式："
echo ""
echo "  [1] 启动Web界面（推荐）"
echo "  [2] 启动命令行界面"
echo "  [3] 安装依赖"
echo "  [0] 退出"
echo "===================================="
echo ""
read -p "请选择 (0-3): " choice

case "$choice" in
    1)
        echo ""
        echo "===================================="
        echo "  🌐 正在启动Web界面..."
        echo "  请在浏览器中打开: http://localhost:7860"
        echo "===================================="
        echo ""
        $PYTHON_CMD run_web_ui.py
        ;;
    2)
        echo ""
        echo "===================================="
        echo "  💻 命令行界面"
        echo "===================================="
        echo ""
        $PYTHON_CMD mimo.py --help
        ;;
    3)
        echo ""
        echo "===================================="
        echo "  📦 安装依赖..."
        echo "===================================="
        echo ""
        pip install -r requirements.txt --upgrade
        echo "✅ 依赖安装完成"
        ;;
    0)
        echo "再见！👋"
        exit 0
        ;;
    *)
        echo "❌ 无效选择"
        ;;
esac
