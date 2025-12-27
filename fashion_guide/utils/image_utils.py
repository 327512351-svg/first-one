"""
图片处理工具
"""
from PIL import Image
import os

def resize_image(image_path, max_width=512, max_height=768):
    """调整图片大小"""
    try:
        img = Image.open(image_path)
        img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
        img.save(image_path)
        return True
    except Exception as e:
        print(f"调整图片大小失败: {e}")
        return False

def combine_images(background_path, overlay_path, output_path, position=(0, 0)):
    """合并图片"""
    try:
        bg = Image.open(background_path)
        overlay = Image.open(overlay_path)
        
        # 如果overlay有透明通道，使用alpha composite
        if overlay.mode == 'RGBA':
            bg.paste(overlay, position, overlay)
        else:
            bg.paste(overlay, position)
        
        bg.save(output_path)
        return True
    except Exception as e:
        print(f"合并图片失败: {e}")
        return False

