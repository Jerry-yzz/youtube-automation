#!/usr/bin/env python3
"""
Web 服务器启动脚本（持久化版本）
"""

import subprocess
import sys
import os

# 进入项目目录
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# 激活虚拟环境
activate = ". venv/bin/activate && "

# 启动 Flask
print("🌐 启动 Web 管理界面")
print("   地址: http://127.0.0.1:8080")
print("   按 Ctrl+C 停止")
print()

cmd = activate + "python scripts/web.py --port 8080"

try:
    subprocess.run(cmd, shell=True, check=True)
except KeyboardInterrupt:
    print("\n🛑 服务已停止")
    sys.exit(0)