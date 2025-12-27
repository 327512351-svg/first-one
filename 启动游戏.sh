#!/bin/bash

# 4人坦克大战游戏启动脚本

echo "=========================================="
echo "4人坦克大战游戏"
echo "=========================================="

# 检查Python
if ! command -v python3 &> /dev/null; then
    echo "错误: 未找到Python3，请先安装Python 3.8+"
    exit 1
fi

# 检查pygame
if ! python3 -c "import pygame" 2>/dev/null; then
    echo "正在安装pygame..."
    pip3 install pygame
fi

# 运行游戏
python3 main.py

