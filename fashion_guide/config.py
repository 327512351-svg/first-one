"""
配置文件
"""
import os
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # dotenv未安装，跳过环境变量加载
    pass

class Config:
    """应用配置"""
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'sqlite:///fashion_guide.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 和风天气API配置
    QWEATHER_API_KEY = os.environ.get('QWEATHER_API_KEY', '')
    QWEATHER_API_URL = 'https://devapi.qweather.com/v7'
    
    # AI图片生成配置
    REPLICATE_API_TOKEN = os.environ.get('REPLICATE_API_TOKEN', '')
    
    # 文件上传配置
    UPLOAD_FOLDER = 'static/images/generated'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB

