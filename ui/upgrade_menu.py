"""
升级选择界面 - Roguelike升级系统
击败Boss后3选1升级
"""
import pygame  # type: ignore
from typing import List, Optional
from engine.config import *
from engine.player import Player


class Upgrade:
    """升级选项类"""
    
    def __init__(self, name: str, description: str, effect_func):
        """
        初始化升级
        :param name: 升级名称
        :param description: 描述
        :param effect_func: 效果函数
        """
        self.name = name
        self.description = description
        self.effect_func = effect_func
    
    def apply(self, player: Player):
        """应用升级"""
        self.effect_func(player)


class UpgradeMenu:
    """升级选择界面"""
    
    def __init__(self, screen: pygame.Surface):
        """
        初始化升级菜单
        :param screen: 屏幕Surface
        """
        self.screen = screen
        self.selected_upgrades: List[Upgrade] = []
        self.selected_index = 0
        
        try:
            from ui.font_utils import get_font
            self.font_title = get_font(48)
            self.font_item = get_font(24)
            self.font_desc = get_font(20)
        except:
            self.font_title = pygame.font.Font(None, 48)
            self.font_item = pygame.font.Font(None, 24)
            self.font_desc = pygame.font.Font(None, 20)
    
    def generate_upgrades(self, player: Player) -> List[Upgrade]:
        """生成升级选项"""
        import random
        
        all_upgrades = [
            Upgrade("力量+10", "增加10点力量", lambda p: setattr(p, 'strength', p.strength + 10) or p._update_attributes()),
            Upgrade("智力+10", "增加10点智力", lambda p: setattr(p, 'intelligence', p.intelligence + 10) or p._update_attributes()),
            Upgrade("体力+10", "增加10点体力", lambda p: setattr(p, 'vitality', p.vitality + 10) or p._update_attributes()),
            Upgrade("精神+10", "增加10点精神", lambda p: setattr(p, 'spirit', p.spirit + 10) or p._update_attributes()),
            Upgrade("生命值上限+50", "增加50点最大生命值", 
                   lambda p: setattr(p, 'max_health', p.max_health + 50) or setattr(p, 'health', p.health + 50)),
            Upgrade("MP上限+30", "增加30点最大MP", 
                   lambda p: setattr(p, 'max_mp', p.max_mp + 30) or setattr(p, 'mp', p.mp + 30)),
            Upgrade("攻击力+20%", "所有攻击伤害+20%", 
                   lambda p: setattr(p, 'base_attack', int(p.base_attack * 1.2))),
            Upgrade("防御力+20%", "防御力+20%", 
                   lambda p: setattr(p, 'base_defense', int(p.base_defense * 1.2))),
            Upgrade("暴击率+10%", "暴击率+10%", None),  # 需要特殊处理
            Upgrade("MP恢复速度+50%", "MP恢复速度+50%", 
                   lambda p: setattr(p, 'mp_recover_rate', p.mp_recover_rate * 1.5)),
            Upgrade("技能冷却-15%", "所有技能冷却时间-15%", None),  # 需要特殊处理
            Upgrade("移动速度+1", "移动速度+1", 
                   lambda p: setattr(p, 'speed', getattr(p, 'speed', FIGHTER_SPEED) + 1)),
        ]
        
        # 随机选择3个
        return random.sample(all_upgrades, min(3, len(all_upgrades)))
    
    def draw(self, upgrades: List[Upgrade]):
        """绘制升级选择界面"""
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        self.screen.blit(overlay, (0, 0))
        
        # 标题
        title = self.font_title.render("选择升级", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title, title_rect)
        
        # 升级选项
        option_width = 400
        option_height = 150
        option_spacing = 20
        start_x = (SCREEN_WIDTH - (len(upgrades) * option_width + (len(upgrades) - 1) * option_spacing)) // 2
        start_y = 200
        
        for i, upgrade in enumerate(upgrades):
            option_x = start_x + i * (option_width + option_spacing)
            option_y = start_y
            
            # 选中高亮
            if i == self.selected_index:
                highlight_color = YELLOW
                bg_color = (50, 50, 50)
            else:
                highlight_color = WHITE
                bg_color = (30, 30, 30)
            
            # 选项框
            option_rect = pygame.Rect(option_x, option_y, option_width, option_height)
            pygame.draw.rect(self.screen, bg_color, option_rect)
            pygame.draw.rect(self.screen, highlight_color, option_rect, 3)
            
            # 升级名称
            name_text = self.font_item.render(f"{i+1}. {upgrade.name}", True, highlight_color)
            self.screen.blit(name_text, (option_x + 10, option_y + 10))
            
            # 描述
            desc_lines = self._wrap_text(upgrade.description, option_width - 20)
            for j, line in enumerate(desc_lines):
                desc_text = self.font_desc.render(line, True, WHITE)
                self.screen.blit(desc_text, (option_x + 10, option_y + 50 + j * 25))
        
        # 提示
        hint_text = self.font_desc.render("按1/2/3选择，或使用方向键切换", True, GRAY)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
        self.screen.blit(hint_text, hint_rect)
    
    def _wrap_text(self, text: str, max_width: int) -> List[str]:
        """文本换行"""
        words = text.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = current_line + (" " if current_line else "") + word
            # 简单估算宽度（每个字符约12像素）
            if len(test_line) * 12 > max_width and current_line:
                lines.append(current_line)
                current_line = word
            else:
                current_line = test_line
        
        if current_line:
            lines.append(current_line)
        
        return lines[:3]  # 最多3行
    
    def handle_input(self, key) -> Optional[int]:
        """
        处理输入
        :param key: 按键
        :return: 选择的索引（如果选择），否则None
        """
        if key == pygame.K_1:
            return 0
        elif key == pygame.K_2:
            return 1
        elif key == pygame.K_3:
            return 2
        elif key == pygame.K_LEFT:
            self.selected_index = max(0, self.selected_index - 1)
        elif key == pygame.K_RIGHT:
            self.selected_index = min(2, self.selected_index + 1)
        elif key == pygame.K_RETURN or key == pygame.K_SPACE:
            return self.selected_index
        
        return None

