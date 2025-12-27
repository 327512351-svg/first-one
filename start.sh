#!/bin/bash

# 办公楼咖啡点单系统启动脚本

echo "正在检查依赖..."

# 检查Flask是否安装
python3 -c "import flask" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "Flask未安装，正在安装依赖..."
    pip3 install --user -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "依赖安装失败，请手动运行: pip3 install -r requirements.txt"
        exit 1
    fi
fi

echo "启动应用..."
echo "访问地址: http://localhost:5000"
echo "管理员账户: admin / admin123"
echo ""
echo "按 Ctrl+C 停止服务器"
echo ""

python3 app.py

