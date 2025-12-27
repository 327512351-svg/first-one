"""
数据库模型
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class News(db.Model):
    """新闻模型"""
    __tablename__ = 'news'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(500), nullable=False, index=True)
    content = db.Column(db.Text, nullable=True)
    summary = db.Column(db.String(1000), nullable=True)
    source = db.Column(db.String(200), nullable=False, index=True)
    url = db.Column(db.String(1000), nullable=False, unique=True, index=True)
    image_url = db.Column(db.String(1000), nullable=True)
    publish_time = db.Column(db.DateTime, nullable=True, index=True)
    crawl_time = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    category = db.Column(db.String(100), nullable=True, index=True)
    views = db.Column(db.Integer, default=0, nullable=False)
    likes = db.Column(db.Integer, default=0, nullable=False)
    is_hot = db.Column(db.Boolean, default=False, nullable=False, index=True)
    
    def __repr__(self):
        return f'<News {self.id}: {self.title[:50]}>'
    
    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'title': self.title,
            'content': self.content,
            'summary': self.summary,
            'source': self.source,
            'url': self.url,
            'image_url': self.image_url,
            'publish_time': self.publish_time.isoformat() if self.publish_time else None,
            'crawl_time': self.crawl_time.isoformat(),
            'category': self.category,
            'views': self.views,
            'likes': self.likes,
            'is_hot': self.is_hot
        }
    
    def increment_views(self):
        """增加浏览量"""
        self.views += 1
        db.session.commit()

