#!/bin/bash
# Start script for Recipe App

cd "$(dirname "$0")"

echo "启动离线菜谱应用..."
echo ""

# Check if placeholder images exist
if [ ! -f "static/images/actions/default.png" ]; then
    echo "生成占位图片..."
    python3 generate_placeholders.py
    echo ""
fi

# Start Flask app
echo "启动Flask应用..."
python3 app.py

