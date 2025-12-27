"""
Generate placeholder images for cooking actions
"""
from PIL import Image, ImageDraw, ImageFont
import os

def create_placeholder_image(action_name, output_path, size=(200, 200)):
    """Create a simple placeholder image with text"""
    # Create image with light background
    img = Image.new('RGB', size, color=(240, 240, 240))
    draw = ImageDraw.Draw(img)
    
    # Draw border
    draw.rectangle([5, 5, size[0]-6, size[1]-6], outline=(200, 200, 200), width=2)
    
    # Draw text
    try:
        # Try to use a nice font
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 24)
    except:
        try:
            font = ImageFont.truetype("arial.ttf", 24)
        except:
            font = ImageFont.load_default()
    
    # Center text
    text = action_name.replace('_', ' ').title()
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    
    x = (size[0] - text_width) // 2
    y = (size[1] - text_height) // 2
    
    draw.text((x, y), text, fill=(100, 100, 100), font=font)
    
    img.save(output_path, 'PNG')
    print(f"Created: {output_path}")

def main():
    actions = {
        'cut': '切配',
        'mix': '混合',
        'fry': '油炸',
        'stir_fry': '翻炒',
        'boil': '焯水',
        'braise': '炖煮',
        'steam': '蒸制',
        'default': '默认'
    }
    
    images_dir = os.path.join(os.path.dirname(__file__), 'static', 'images', 'actions')
    os.makedirs(images_dir, exist_ok=True)
    
    for action, chinese_name in actions.items():
        output_path = os.path.join(images_dir, f'{action}.png')
        create_placeholder_image(chinese_name, output_path)
    
    print("\n所有占位图片已生成！")
    print("你可以用实际的烹饪动作图片替换这些占位图片。")

if __name__ == '__main__':
    main()

