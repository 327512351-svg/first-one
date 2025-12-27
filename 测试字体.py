#!/usr/bin/env python3
"""
测试中文字体显示
"""
import pygame
import sys

def test_fonts():
    """测试字体加载"""
    pygame.init()
    
    # 创建测试窗口
    screen = pygame.display.set_mode((800, 600))
    pygame.display.set_caption("字体测试")
    
    clock = pygame.time.Clock()
    
    # 测试文本
    test_texts = [
        "坦克大战",
        "创建主机",
        "加入游戏",
        "玩家 1",
        "生命: 3/3",
        "游戏结束",
        "你赢了！"
    ]
    
    # 尝试加载字体
    try:
        from ui.font_utils import get_font
        font = get_font(36)
        print("✅ 使用自定义字体工具")
    except Exception as e:
        print(f"❌ 字体工具加载失败: {e}")
        font = pygame.font.Font(None, 36)
        print("⚠️  使用默认字体（可能不支持中文）")
    
    running = True
    y_offset = 50
    
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
        
        # 绘制背景
        screen.fill((20, 20, 40))
        
        # 绘制测试文本
        y = y_offset
        for i, text in enumerate(test_texts):
            try:
                text_surface = font.render(text, True, (255, 255, 255))
                screen.blit(text_surface, (50, y))
                print(f"✅ '{text}' 渲染成功")
            except Exception as e:
                error_text = font.render(f"错误: {text}", True, (255, 0, 0))
                screen.blit(error_text, (50, y))
                print(f"❌ '{text}' 渲染失败: {e}")
            y += 50
        
        # 提示
        hint_font = pygame.font.Font(None, 24)
        hint = hint_font.render("按ESC退出", True, (128, 128, 128))
        screen.blit(hint, (50, 550))
        
        pygame.display.flip()
        clock.tick(60)
    
    pygame.quit()
    print("\n字体测试完成")

if __name__ == "__main__":
    test_fonts()

