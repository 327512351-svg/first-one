"""
和风天气API服务
"""
import requests
from config import Config

class WeatherService:
    """天气服务类"""
    
    def __init__(self):
        self.api_key = Config.QWEATHER_API_KEY
        self.base_url = Config.QWEATHER_API_URL
    
    def get_weather(self, lat, lon):
        """
        获取实时天气信息
        :param lat: 纬度
        :param lon: 经度
        :return: 天气数据字典
        """
        if not self.api_key:
            # 如果没有API密钥，返回模拟数据用于测试
            return self._get_mock_weather()
        
        try:
            # 先获取位置信息
            location_url = f"{self.base_url}/city/lookup"
            location_params = {
                'location': f"{lon},{lat}",
                'key': self.api_key
            }
            
            location_response = requests.get(location_url, params=location_params, timeout=10)
            location_data = location_response.json()
            
            if location_data.get('code') != '200' or not location_data.get('location'):
                return self._get_mock_weather()
            
            location_id = location_data['location'][0]['id']
            city_name = location_data['location'][0]['name']
            
            # 获取实时天气
            weather_url = f"{self.base_url}/weather/now"
            weather_params = {
                'location': location_id,
                'key': self.api_key
            }
            
            weather_response = requests.get(weather_url, params=weather_params, timeout=10)
            weather_data = weather_response.json()
            
            if weather_data.get('code') != '200':
                return self._get_mock_weather()
            
            now = weather_data.get('now', {})
            
            return {
                'city': city_name,
                'temp': float(now.get('temp', 20)),
                'feelsLike': float(now.get('feelsLike', 20)),
                'text': now.get('text', '晴'),
                'windSpeed': float(now.get('windSpeed', 0)),
                'humidity': float(now.get('humidity', 50)),
                'precip': float(now.get('precip', 0)),
                'pressure': float(now.get('pressure', 1013)),
                'vis': float(now.get('vis', 10))
            }
            
        except Exception as e:
            print(f"获取天气信息失败: {e}")
            return self._get_mock_weather()
    
    def _get_mock_weather(self):
        """返回模拟天气数据（用于测试）"""
        return {
            'city': '北京',
            'temp': 22.0,
            'feelsLike': 24.0,
            'text': '晴',
            'windSpeed': 5.0,
            'humidity': 60.0,
            'precip': 0.0,
            'pressure': 1013.0,
            'vis': 10.0
        }

