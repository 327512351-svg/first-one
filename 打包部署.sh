#!/bin/bash

# 办公楼咖啡点单系统 - 打包脚本

echo "=========================================="
echo "  办公楼咖啡点单系统 - 打包部署"
echo "=========================================="
echo ""

# 设置打包文件名
PACKAGE_NAME="coffee_shop_demo_$(date +%Y%m%d_%H%M%S)"
PACKAGE_DIR="deploy_package"

echo "正在创建部署包..."

# 创建临时打包目录
rm -rf $PACKAGE_DIR
mkdir -p $PACKAGE_DIR

# 复制必要文件
echo "复制项目文件..."
cp app.py $PACKAGE_DIR/
cp models.py $PACKAGE_DIR/
cp utils.py $PACKAGE_DIR/
cp requirements.txt $PACKAGE_DIR/
cp README.md $PACKAGE_DIR/

# 复制目录
echo "复制目录..."
cp -r routes $PACKAGE_DIR/
cp -r templates $PACKAGE_DIR/
cp -r static $PACKAGE_DIR/

# 创建部署说明文件
echo "创建部署说明..."
cat > $PACKAGE_DIR/部署说明.txt << 'EOF'
==========================================
  办公楼咖啡点单系统 - 部署说明
==========================================

一、系统要求
-----------
- Python 3.7 或更高版本
- pip 包管理器

二、安装步骤
-----------

1. 解压文件包
   将压缩包解压到任意目录

2. 安装Python依赖
   打开终端/命令提示符，进入解压后的目录，运行：
   
   Windows:
     pip install -r requirements.txt
   
   macOS/Linux:
     pip3 install -r requirements.txt
   
   如果遇到权限问题，使用：
     pip3 install --user -r requirements.txt

3. 启动应用
   
   Windows:
     python app.py
   
   macOS/Linux:
     python3 app.py

4. 访问应用
   打开浏览器访问: http://localhost:5001

三、默认账户
-----------
管理员账户:
  用户名: admin
  密码: admin123

四、功能说明
-----------
- 客户可以浏览产品、添加到购物车、下单
- 管理员可以管理产品、订单、企业
- 支持手机和桌面访问

五、常见问题
-----------

Q: 提示 "ModuleNotFoundError: No module named 'flask'"
A: 需要先安装依赖，运行: pip3 install -r requirements.txt

Q: 端口5001被占用
A: 修改 app.py 最后一行的端口号，例如改为 5002

Q: 数据库文件在哪里？
A: 首次运行会自动创建 coffee_shop.db 文件

六、技术支持
-----------
如有问题，请查看 README.md 文件获取更多信息。

==========================================
EOF

# 创建快速启动脚本
echo "创建启动脚本..."

# Windows批处理文件
cat > $PACKAGE_DIR/启动应用.bat << 'EOF'
@echo off
echo 正在启动办公楼咖啡点单系统...
echo.
python app.py
pause
EOF

# macOS/Linux启动脚本
cat > $PACKAGE_DIR/启动应用.sh << 'EOF'
#!/bin/bash
echo "正在启动办公楼咖啡点单系统..."
python3 app.py
EOF
chmod +x $PACKAGE_DIR/启动应用.sh

# 创建.gitignore（如果接收者使用git）
cat > $PACKAGE_DIR/.gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# Flask
instance/
.webassets-cache

# 数据库
*.db
*.sqlite
*.sqlite3

# 上传文件
uploads/
static/images/*.jpg
static/images/*.png
static/images/*.gif

# IDE
.vscode/
.idea/
*.swp
*.swo

# 系统文件
.DS_Store
Thumbs.db
EOF

# 打包成tar.gz
echo "正在压缩..."
tar -czf ${PACKAGE_NAME}.tar.gz $PACKAGE_DIR/

# 也创建zip格式（Windows友好）
if command -v zip &> /dev/null; then
    echo "创建ZIP格式..."
    zip -r ${PACKAGE_NAME}.zip $PACKAGE_DIR/ -x "*.DS_Store" "*/__pycache__/*"
fi

# 清理临时目录
rm -rf $PACKAGE_DIR

echo ""
echo "=========================================="
echo "  打包完成！"
echo "=========================================="
echo ""
echo "生成的文件:"
ls -lh ${PACKAGE_NAME}.* 2>/dev/null | awk '{print "  - " $9 " (" $5 ")"}'
echo ""
echo "现在可以将压缩包分享给其他人了！"
echo ""

