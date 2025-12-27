"""
穿衣指南应用主文件
"""
from flask import Flask
from config import Config
from models import db
import os

app = Flask(__name__)
app.config.from_object(Config)

# 确保上传目录存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# 初始化数据库
db.init_app(app)

# 导入路由
from routes.main import main_bp
from routes.api import api_bp

# 注册蓝图
app.register_blueprint(main_bp)
app.register_blueprint(api_bp)

def init_db():
    """初始化数据库"""
    with app.app_context():
        db.create_all()
        print("数据库初始化完成！")

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5002)

