"""
API路由
"""
from flask import Blueprint, request, jsonify, session
from services.weather_service import WeatherService
from services.clothing_service import ClothingService
from services.ai_service import AIService
from models import db, UserPreference, RecommendationHistory
import uuid

api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/weather', methods=['POST'])
def get_weather():
    """获取天气信息"""
    try:
        data = request.json
        lat = data.get('lat')
        lon = data.get('lon')
        
        if not lat or not lon:
            return jsonify({'error': '缺少位置信息'}), 400
        
        weather_service = WeatherService()
        weather_data = weather_service.get_weather(lat, lon)
        
        if weather_data:
            return jsonify(weather_data)
        else:
            return jsonify({'error': '获取天气信息失败'}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/recommend', methods=['POST'])
def get_recommendation():
    """获取服装推荐"""
    try:
        data = request.json
        gender = data.get('gender')
        weather_data = data.get('weather')
        
        if not gender or not weather_data:
            return jsonify({'error': '缺少必要参数'}), 400
        
        # 生成推荐
        clothing_service = ClothingService()
        recommendation = clothing_service.get_recommendation(gender, weather_data)
        
        return jsonify(recommendation)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/generate-clothing', methods=['POST'])
def generate_clothing():
    """生成服装图片"""
    try:
        data = request.json
        gender = data.get('gender')
        clothing_items = data.get('clothing_items', [])
        weather_condition = data.get('weather_condition', '')
        
        if not gender or not clothing_items:
            return jsonify({'error': '缺少必要参数'}), 400
        
        ai_service = AIService()
        image_url = ai_service.generate_clothing_image(gender, clothing_items, weather_condition)
        
        # 即使没有生成图片，也返回成功（前端会显示推荐信息）
        return jsonify({
            'image_url': image_url,
            'message': '推荐信息已生成' if not image_url else '图片生成成功'
        })
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/save-preference', methods=['POST'])
def save_preference():
    """保存用户偏好"""
    try:
        data = request.json
        
        # 获取或创建session_id
        if 'session_id' not in session:
            session['session_id'] = str(uuid.uuid4())
        
        session_id = session['session_id']
        
        # 查找或创建用户偏好
        preference = UserPreference.query.filter_by(session_id=session_id).first()
        if not preference:
            preference = UserPreference(session_id=session_id)
            db.session.add(preference)
        
        preference.gender = data.get('gender', preference.gender)
        preference.location_lat = data.get('lat', preference.location_lat)
        preference.location_lon = data.get('lon', preference.location_lon)
        preference.city = data.get('city', preference.city)
        
        db.session.commit()
        
        return jsonify({'success': True, 'session_id': session_id})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@api_bp.route('/save-history', methods=['POST'])
def save_history():
    """保存推荐历史"""
    try:
        data = request.json
        
        if 'session_id' not in session:
            return jsonify({'error': '未找到session'}), 400
        
        session_id = session['session_id']
        
        history = RecommendationHistory(
            session_id=session_id,
            weather_temp=data.get('weather_temp'),
            weather_condition=data.get('weather_condition'),
            gender=data.get('gender'),
            recommendation=data.get('recommendation'),
            clothing_image_url=data.get('clothing_image_url')
        )
        
        db.session.add(history)
        db.session.commit()
        
        return jsonify({'success': True})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

