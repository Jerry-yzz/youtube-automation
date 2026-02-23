#!/bin/bash

# YouTube 自动化二创 - 安装脚本

echo "🚀 YouTube 自动化二创系统 - 安装"
echo "================================"

# 检查 Python
if ! command -v python3 &> /dev/null; then
    echo "❌ 请先安装 Python 3.9+"
    exit 1
fi

echo "✅ Python 版本: $(python3 --version)"

# 检查 FFmpeg
if ! command -v ffmpeg &> /dev/null; then
    echo ""
    echo "⚠️  FFmpeg 未安装"
    echo ""
    echo "请根据系统安装:"
    echo "  macOS:   brew install ffmpeg"
    echo "  Ubuntu:  sudo apt install ffmpeg"
    echo "  Windows: https://ffmpeg.org/download.html"
    exit 1
fi

echo "✅ FFmpeg 版本: $(ffmpeg -version | head -1)"

# 创建虚拟环境
echo ""
echo "📦 创建虚拟环境..."
python3 -m venv venv
source venv/bin/activate

# 安装依赖
echo ""
echo "📥 安装 Python 依赖..."
pip install --upgrade pip
pip install -r requirements.txt

# 创建目录
echo ""
echo "📁 创建项目目录..."
mkdir -p downloads output config

# 下载 Whisper 模型
echo ""
echo "🤖 预下载 Whisper 模型 (base)..."
python3 -c "import whisper; whisper.load_model('base')"

echo ""
echo "✅ 安装完成!"
echo ""
echo "使用方法:"
echo "  1. 激活环境: source venv/bin/activate"
echo "  2. 配置频道: 编辑 config/channels.json"
echo "  3. 运行:     python scripts/main.py"
echo ""
echo "详细文档: README.md"