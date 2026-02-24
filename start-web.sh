#!/bin/bash
# 启动 Web 管理界面

cd "$(dirname "$0")/.."
source venv/bin/activate

echo "🌐 启动 YouTube 自动化 - Web 管理界面"
echo "=================================="
echo ""

# 默认端口
PORT=${1:-5000}

echo "地址: http://127.0.0.1:$PORT"
echo "按 Ctrl+C 停止"
echo ""

python scripts/web.py --port $PORT