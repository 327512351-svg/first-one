"""
创建占位图片
"""
from PIL import Image, ImageDraw, ImageFont
import os

def create_placeholder():
    """创建占位图片"""
    # 创建图片
    img = Image.new('RGB', (512, 768), color='#f0f0f0')
    draw = ImageDraw.Draw(img)
    
    # 绘制文字
    try:
        # 尝试使用系统字体
        font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 40)
    except:
        try:
            font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 40)
        except:
            font = ImageFont.load_default()
    
    text = "服装图片\n生成中..."
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    position = ((512 - text_width) // 2, (768 - text_height) // 2)
    draw.text(position, text, fill='#999', font=font)
    
    # 保存图片
    placeholder_path = os.path.join(os.path.dirname(__file__), '..', 'static', 'images', 'placeholder.png')
    os.makedirs(os.path.dirname(placeholder_path), exist_ok=True)
    img.save(placeholder_path)
    print(f"占位图片已创建: {placeholder_path}")

if __name__ == '__main__':
    create_placeholder()

