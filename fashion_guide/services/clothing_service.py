"""
服装推荐服务
"""
import json

class ClothingService:
    """服装推荐服务类"""
    
    def __init__(self):
        # 定义不同温度区间的服装推荐
        self.temperature_rules = {
            'very_cold': {'min': -999, 'max': 0, 'name': '极冷'},
            'cold': {'min': 0, 'max': 10, 'name': '寒冷'},
            'cool': {'min': 10, 'max': 18, 'name': '凉爽'},
            'mild': {'min': 18, 'max': 25, 'name': '温和'},
            'warm': {'min': 25, 'max': 30, 'name': '温暖'},
            'hot': {'min': 30, 'max': 999, 'name': '炎热'}
        }
    
    def get_recommendation(self, gender, weather_data):
        """
        根据天气和性别生成服装推荐
        :param gender: 'male' 或 'female'
        :param weather_data: 天气数据字典
        :return: 推荐结果字典
        """
        temp = weather_data.get('temp', 20)
        condition = weather_data.get('text', '晴')
        wind_speed = weather_data.get('windSpeed', 0)
        precip = weather_data.get('precip', 0)
        
        # 确定温度区间
        temp_category = self._get_temperature_category(temp)
        
        # 生成推荐
        recommendation = {
            'temperature_category': temp_category,
            'temperature': temp,
            'condition': condition,
            'outfit': self._generate_outfit(gender, temp_category, condition, wind_speed, precip),
            'description': self._generate_description(gender, temp_category, condition, temp)
        }
        
        return recommendation
    
    def _get_temperature_category(self, temp):
        """根据温度确定类别"""
        for key, rule in self.temperature_rules.items():
            if rule['min'] < temp <= rule['max']:
                return key
        return 'mild'
    
    def _generate_outfit(self, gender, temp_category, condition, wind_speed, precip):
        """生成服装搭配"""
        outfit = {
            'top': '',
            'bottom': '',
            'outerwear': '',
            'shoes': '',
            'accessories': []
        }
        
        is_rainy = '雨' in condition or precip > 0
        is_windy = wind_speed > 7
        
        if gender == 'male':
            outfit.update(self._get_male_outfit(temp_category, is_rainy, is_windy))
        else:
            outfit.update(self._get_female_outfit(temp_category, is_rainy, is_windy))
        
        return outfit
    
    def _get_male_outfit(self, temp_category, is_rainy, is_windy):
        """男性服装推荐"""
        outfit = {}
        
        if temp_category == 'very_cold':
            outfit = {
                'top': '厚毛衣或保暖内衣',
                'bottom': '加厚长裤',
                'outerwear': '羽绒服或厚棉服',
                'shoes': '保暖靴子',
                'accessories': ['围巾', '手套', '帽子']
            }
        elif temp_category == 'cold':
            outfit = {
                'top': '长袖T恤或薄毛衣',
                'bottom': '长裤',
                'outerwear': '厚外套或风衣',
                'shoes': '运动鞋或休闲鞋',
                'accessories': ['围巾'] if is_windy else []
            }
        elif temp_category == 'cool':
            outfit = {
                'top': '长袖T恤或薄长袖',
                'bottom': '长裤或牛仔裤',
                'outerwear': '薄外套或夹克',
                'shoes': '运动鞋或休闲鞋',
                'accessories': []
            }
        elif temp_category == 'mild':
            outfit = {
                'top': '短袖T恤或薄长袖',
                'bottom': '长裤或休闲裤',
                'outerwear': '薄外套（可选）',
                'shoes': '运动鞋或休闲鞋',
                'accessories': []
            }
        elif temp_category == 'warm':
            outfit = {
                'top': '短袖T恤或Polo衫',
                'bottom': '短裤或薄长裤',
                'outerwear': '',
                'shoes': '运动鞋或凉鞋',
                'accessories': ['太阳镜']
            }
        else:  # hot
            outfit = {
                'top': '短袖T恤或背心',
                'bottom': '短裤',
                'outerwear': '',
                'shoes': '凉鞋或透气运动鞋',
                'accessories': ['太阳镜', '帽子']
            }
        
        # 雨天调整
        if is_rainy:
            outfit['outerwear'] = '雨衣或防水外套'
            outfit['shoes'] = '防水鞋或雨靴'
            if '帽子' not in outfit['accessories']:
                outfit['accessories'].append('雨伞')
        
        return outfit
    
    def _get_female_outfit(self, temp_category, is_rainy, is_windy):
        """女性服装推荐"""
        outfit = {}
        
        if temp_category == 'very_cold':
            outfit = {
                'top': '厚毛衣或保暖打底衫',
                'bottom': '加厚打底裤或长裤',
                'outerwear': '羽绒服或厚大衣',
                'shoes': '保暖靴子或雪地靴',
                'accessories': ['围巾', '手套', '毛线帽']
            }
        elif temp_category == 'cold':
            outfit = {
                'top': '长袖打底衫或薄毛衣',
                'bottom': '长裤或打底裤配裙子',
                'outerwear': '厚外套或风衣',
                'shoes': '短靴或运动鞋',
                'accessories': ['围巾', '贝雷帽'] if is_windy else ['围巾']
            }
        elif temp_category == 'cool':
            outfit = {
                'top': '长袖T恤或薄长袖',
                'bottom': '长裤、牛仔裤或长裙',
                'outerwear': '薄外套、针织开衫或牛仔外套',
                'shoes': '运动鞋、短靴或单鞋',
                'accessories': []
            }
        elif temp_category == 'mild':
            outfit = {
                'top': '短袖T恤、衬衫或薄长袖',
                'bottom': '长裤、休闲裤或中长裙',
                'outerwear': '薄外套或针织开衫（可选）',
                'shoes': '运动鞋、单鞋或短靴',
                'accessories': []
            }
        elif temp_category == 'warm':
            outfit = {
                'top': '短袖T恤、吊带或薄衬衫',
                'bottom': '短裤、短裙或薄长裤',
                'outerwear': '',
                'shoes': '凉鞋、单鞋或运动鞋',
                'accessories': ['太阳镜', '遮阳帽']
            }
        else:  # hot
            outfit = {
                'top': '短袖T恤、吊带或背心',
                'bottom': '短裤或短裙',
                'outerwear': '',
                'shoes': '凉鞋或透气运动鞋',
                'accessories': ['太阳镜', '遮阳帽', '防晒霜']
            }
        
        # 雨天调整
        if is_rainy:
            outfit['outerwear'] = '雨衣或防水外套'
            outfit['shoes'] = '防水鞋或雨靴'
            if '雨伞' not in outfit['accessories']:
                outfit['accessories'].append('雨伞')
        
        return outfit
    
    def _generate_description(self, gender, temp_category, condition, temp):
        """生成推荐描述"""
        gender_text = '男士' if gender == 'male' else '女士'
        temp_name = self.temperature_rules[temp_category]['name']
        
        descriptions = {
            'very_cold': f'今天天气{temp_name}（{temp}°C），建议{gender_text}穿着厚实保暖的衣物，注意防寒。',
            'cold': f'今天天气{temp_name}（{temp}°C），建议{gender_text}穿着保暖衣物，可以搭配外套。',
            'cool': f'今天天气{temp_name}（{temp}°C），建议{gender_text}穿着轻薄外套，注意早晚温差。',
            'mild': f'今天天气{temp_name}（{temp}°C），{gender_text}可以穿着舒适的日常服装。',
            'warm': f'今天天气{temp_name}（{temp}°C），建议{gender_text}穿着轻薄透气的衣物，注意防晒。',
            'hot': f'今天天气{temp_name}（{temp}°C），建议{gender_text}穿着清凉透气的衣物，注意防暑降温。'
        }
        
        base_desc = descriptions.get(temp_category, descriptions['mild'])
        
        if '雨' in condition:
            base_desc += ' 今天有雨，记得带雨具。'
        
        return base_desc

