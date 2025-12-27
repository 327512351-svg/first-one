"""
数据库模型
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class UserPreference(db.Model):
    """用户偏好设置"""
    __tablename__ = 'user_preferences'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(100), unique=True, nullable=False)
    gender = db.Column(db.String(10), nullable=False)  # 'male' or 'female'
    location_lat = db.Column(db.Float)
    location_lon = db.Column(db.Float)
    city = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'gender': self.gender,
            'city': self.city,
            'location': {'lat': self.location_lat, 'lon': self.location_lon}
        }

class RecommendationHistory(db.Model):
    """推荐历史记录"""
    __tablename__ = 'recommendation_history'
    
    id = db.Column(db.Integer, primary_key=True)
    session_id = db.Column(db.String(100), nullable=False)
    weather_temp = db.Column(db.Float)
    weather_condition = db.Column(db.String(50))
    gender = db.Column(db.String(10))
    recommendation = db.Column(db.Text)  # JSON格式存储推荐内容
    clothing_image_url = db.Column(db.String(500))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'id': self.id,
            'weather_temp': self.weather_temp,
            'weather_condition': self.weather_condition,
            'gender': self.gender,
            'recommendation': self.recommendation,
            'clothing_image_url': self.clothing_image_url,
            'created_at': self.created_at.isoformat()
        }

