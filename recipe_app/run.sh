#!/bin/bash
# 启动离线菜谱应用

cd "$(dirname "$0")/.."

# 设置 Python 路径
export PYTHONPATH="$(pwd):$PYTHONPATH"

echo "正在启动离线菜谱应用..."
echo "访问地址: http://localhost:5008"
echo ""
echo "按 Ctrl+C 停止应用"
echo ""

# 启动 Flask 应用
cd recipe_app
python3 app.py

