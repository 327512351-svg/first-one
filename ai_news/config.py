"""
AI新闻应用配置文件
"""
import os
from pathlib import Path

class Config:
    """应用配置"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'ai-news-secret-key-2024'
    
    # 数据库配置
    BASE_DIR = Path(__file__).resolve().parent
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        f'sqlite:///{BASE_DIR}/instance/ai_news.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 爬虫配置
    CRAWLER_INTERVAL = int(os.environ.get('CRAWLER_INTERVAL', 3600))  # 默认1小时
    CRAWLER_REQUEST_DELAY = float(os.environ.get('CRAWLER_REQUEST_DELAY', 2.0))  # 请求间隔（秒）
    CRAWLER_USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    
    # 新闻配置
    NEWS_PER_PAGE = 20
    HOT_NEWS_THRESHOLD = 100  # 浏览量阈值
    HOT_NEWS_DAYS = 7  # 7天内的新闻才可能成为爆款
    
    # 图片配置
    UPLOAD_FOLDER = str(BASE_DIR / 'static' / 'images')
    MAX_IMAGE_SIZE = 5 * 1024 * 1024  # 5MB

