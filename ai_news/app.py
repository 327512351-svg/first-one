"""
AI新闻应用主文件
"""
from flask import Flask
from config import Config
from models import db
import os
from pathlib import Path

app = Flask(__name__)
app.config.from_object(Config)

# 确保必要的目录存在
db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
db_dir = Path(db_path).parent
os.makedirs(db_dir, exist_ok=True)
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# 初始化数据库
db.init_app(app)

# 导入路由
from routes.main import main_bp
app.register_blueprint(main_bp)

def init_db():
    """初始化数据库"""
    with app.app_context():
        db.create_all()
        print("数据库初始化完成！")

if __name__ == '__main__':
    init_db()
    # 启动定时任务
    from services.scheduler import start_scheduler
    start_scheduler(app)
    
    app.run(debug=True, host='0.0.0.0', port=5003)

