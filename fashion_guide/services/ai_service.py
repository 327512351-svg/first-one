"""
AI图片生成服务
"""
import replicate
import requests
import os
from config import Config
from flask import url_for
from datetime import datetime

class AIService:
    """AI图片生成服务类"""
    
    def __init__(self):
        self.api_token = Config.REPLICATE_API_TOKEN
        self.upload_folder = Config.UPLOAD_FOLDER
        os.makedirs(self.upload_folder, exist_ok=True)
        
        # 设置Replicate API token
        if self.api_token:
            os.environ['REPLICATE_API_TOKEN'] = self.api_token
    
    def generate_clothing_image(self, gender, clothing_items, weather_condition):
        """
        生成服装图片
        :param gender: 'male' 或 'female'
        :param clothing_items: 服装项目列表
        :param weather_condition: 天气状况
        :return: 图片URL
        """
        # 如果没有API密钥，返回占位图片
        if not self.api_token:
            return self._get_placeholder_image()
        
        try:
            # 生成提示词
            prompt = self._build_prompt(gender, clothing_items, weather_condition)
            
            # 调用Replicate API (使用更新的模型)
            output = replicate.run(
                "stability-ai/sdxl:39ed52f2a78e934b3ba6e2a89f5b1c712de7dfea535525255b1aa35c5565e08b",
                input={
                    "prompt": prompt,
                    "negative_prompt": "blurry, low quality, distorted, ugly, bad anatomy, nsfw",
                    "width": 512,
                    "height": 768,
                    "num_outputs": 1,
                    "guidance_scale": 7.5,
                    "num_inference_steps": 30
                }
            )
            
            if output and len(output) > 0:
                image_url = output[0]
                # 下载并保存图片
                saved_path = self._save_image(image_url)
                return saved_path
            else:
                return self._get_placeholder_image()
                
        except Exception as e:
            print(f"AI图片生成失败: {e}")
            return self._get_placeholder_image()
    
    def _build_prompt(self, gender, clothing_items, weather_condition):
        """构建AI提示词"""
        gender_text = "anime style male character" if gender == 'male' else "anime style female character"
        
        # 提取服装描述
        outfit_desc = []
        if isinstance(clothing_items, dict):
            if clothing_items.get('top'):
                outfit_desc.append(clothing_items['top'])
            if clothing_items.get('bottom'):
                outfit_desc.append(clothing_items['bottom'])
            if clothing_items.get('outerwear'):
                outfit_desc.append(clothing_items['outerwear'])
            if clothing_items.get('shoes'):
                outfit_desc.append(clothing_items['shoes'])
        elif isinstance(clothing_items, list):
            outfit_desc = clothing_items
        
        clothing_text = ", ".join(outfit_desc) if outfit_desc else "casual clothing"
        
        prompt = f"{gender_text}, wearing {clothing_text}, {weather_condition} weather, full body, high quality, detailed, anime art style, vibrant colors, clean background"
        
        return prompt
    
    def _save_image(self, image_url):
        """下载并保存图片"""
        try:
            response = requests.get(image_url, timeout=30)
            if response.status_code == 200:
                # 生成文件名
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"clothing_{timestamp}.png"
                filepath = os.path.join(self.upload_folder, filename)
                
                # 保存文件
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                # 返回相对URL
                return f"/static/images/generated/{filename}"
            else:
                return self._get_placeholder_image()
        except Exception as e:
            print(f"保存图片失败: {e}")
            return self._get_placeholder_image()
    
    def _get_placeholder_image(self):
        """返回占位图片URL"""
        # 返回一个占位图片路径，实际应用中可以使用默认图片
        # 如果占位图片不存在，返回None，前端会处理
        placeholder_path = os.path.join(os.path.dirname(__file__), '..', 'static', 'images', 'placeholder.png')
        if os.path.exists(placeholder_path):
            return "/static/images/placeholder.png"
        return None

