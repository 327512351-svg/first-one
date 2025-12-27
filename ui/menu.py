"""
主菜单界面
"""
import pygame  # type: ignore
from engine.config import *
from ui.font_utils import get_font


class Menu:
    """主菜单类"""
    
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.selected_option = 0
        self.options = [
            "创建主机",
            "加入游戏",
            "单人游戏",
            "退出"
        ]
        self.font_title = get_font(72)
        self.font_option = get_font(48)
        self.font_small = get_font(24)
    
    def draw(self):
        """绘制菜单"""
        self.screen.fill((20, 20, 40))
        
        # 标题
        title_text = self.font_title.render("游戏菜单", True, WHITE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title_text, title_rect)
        
        # 选项
        start_y = 300
        spacing = 80
        
        for i, option in enumerate(self.options):
            color = YELLOW if i == self.selected_option else WHITE
            text = self.font_option.render(option, True, color)
            rect = text.get_rect(center=(SCREEN_WIDTH // 2, start_y + i * spacing))
            
            # 选中指示器
            if i == self.selected_option:
                indicator = pygame.Rect(rect.x - 30, rect.y + rect.height // 2 - 2, 20, 4)
                pygame.draw.rect(self.screen, YELLOW, indicator)
            
            self.screen.blit(text, rect)
        
        # 提示
        hint_text = self.font_small.render("使用方向键选择，回车确认", True, GRAY)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(hint_text, hint_rect)
    
    def handle_event(self, event: pygame.event.Event) -> str:
        """
        处理事件
        :return: 选择的选项，None表示无选择
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_option = (self.selected_option - 1) % len(self.options)
            elif event.key == pygame.K_DOWN:
                self.selected_option = (self.selected_option + 1) % len(self.options)
            elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                return self.options[self.selected_option]
        return None

