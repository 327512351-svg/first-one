"""
DNF风格HUD - 游戏内UI
显示HP/MP条、连击数、技能栏等
"""
import pygame  # type: ignore
from engine.config import *
from engine.player import Player
from engine.combo import ComboSystem
from engine.skill import SkillTree


class DNFHUD:
    """DNF风格HUD类"""
    
    def __init__(self, screen: pygame.Surface):
        """
        初始化HUD
        :param screen: 屏幕Surface
        """
        self.screen = screen
        
        # 字体
        try:
            from ui.font_utils import get_font
            self.font_small = get_font(20)
            self.font_medium = get_font(24)
            self.font_large = get_font(36)
            self.font_combo = get_font(64)
        except:
            self.font_small = pygame.font.Font(None, 20)
            self.font_medium = pygame.font.Font(None, 24)
            self.font_large = pygame.font.Font(None, 36)
            self.font_combo = pygame.font.Font(None, 64)
    
    def draw(self, player: Player, combo_system: ComboSystem, skill_tree: SkillTree = None,
             round_num: int = 1, room_progress: tuple = None):
        """
        绘制HUD
        :param player: 玩家对象
        :param combo_system: 连击系统
        :param skill_tree: 技能树
        :param round_num: 当前回合数
        :param room_progress: 房间进度 (已废弃，保留兼容性)
        """
        # 绘制HP条
        self._draw_hp_bar(player)
        
        # 绘制MP条
        self._draw_mp_bar(player)
        
        # 绘制连击数
        if combo_system.is_active():
            self._draw_combo(combo_system)
        
        # 绘制技能栏
        if skill_tree:
            self._draw_skill_bar(skill_tree, player)
        
        # 绘制角色信息（显示回合数）
        self._draw_player_info(player, round_num, None)
    
    def _draw_hp_bar(self, player: Player):
        """绘制HP条"""
        bar_width = 300
        bar_height = 30
        bar_x = 10
        bar_y = 10
        
        # HP条背景
        pygame.draw.rect(self.screen, (50, 0, 0), (bar_x, bar_y, bar_width, bar_height))
        
        # HP条（红色）
        hp_ratio = player.health / player.max_health
        hp_width = int(bar_width * hp_ratio)
        pygame.draw.rect(self.screen, RED, (bar_x, bar_y, hp_width, bar_height))
        
        # HP条边框
        pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)
        
        # HP文字
        hp_text = self.font_medium.render(f"HP: {int(player.health)}/{int(player.max_health)}", True, WHITE)
        text_rect = hp_text.get_rect(center=(bar_x + bar_width // 2, bar_y + bar_height // 2))
        self.screen.blit(hp_text, text_rect)
    
    def _draw_mp_bar(self, player: Player):
        """绘制MP条"""
        bar_width = 300
        bar_height = 25
        bar_x = 10
        bar_y = 45
        
        # MP条背景
        pygame.draw.rect(self.screen, (0, 0, 50), (bar_x, bar_y, bar_width, bar_height))
        
        # MP条（蓝色）
        mp_ratio = player.mp / player.max_mp
        mp_width = int(bar_width * mp_ratio)
        pygame.draw.rect(self.screen, BLUE, (bar_x, bar_y, mp_width, bar_height))
        
        # MP条边框
        pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)
        
        # MP文字
        mp_text = self.font_small.render(f"MP: {int(player.mp)}/{int(player.max_mp)}", True, WHITE)
        text_rect = mp_text.get_rect(center=(bar_x + bar_width // 2, bar_y + bar_height // 2))
        self.screen.blit(mp_text, text_rect)
    
    def _draw_combo(self, combo_system: ComboSystem):
        """绘制连击数"""
        combo_count = combo_system.get_combo_count()
        
        if combo_count > 1:
            # 连击数（大号，屏幕中央上方）
            combo_text = self.font_combo.render(f"{combo_count} COMBO", True, YELLOW)
            combo_rect = combo_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
            
            # 描边效果
            for offset in [(-2, -2), (-2, 2), (2, -2), (2, 2)]:
                outline_text = self.font_combo.render(f"{combo_count} COMBO", True, BLACK)
                outline_rect = outline_text.get_rect(center=(SCREEN_WIDTH // 2 + offset[0], 100 + offset[1]))
                self.screen.blit(outline_text, outline_rect)
            
            self.screen.blit(combo_text, combo_rect)
            
            # 连击时间条
            combo_timer = combo_system.combo_timer
            combo_timeout = COMBO_TIMEOUT
            timer_ratio = combo_timer / combo_timeout
            
            timer_width = 200
            timer_height = 5
            timer_x = SCREEN_WIDTH // 2 - timer_width // 2
            timer_y = 150
            
            pygame.draw.rect(self.screen, (50, 50, 50), (timer_x, timer_y, timer_width, timer_height))
            pygame.draw.rect(self.screen, YELLOW, (timer_x, timer_y, int(timer_width * timer_ratio), timer_height))
            pygame.draw.rect(self.screen, WHITE, (timer_x, timer_y, timer_width, timer_height), 1)
    
    def _draw_skill_bar(self, skill_tree: SkillTree, player: Player):
        """绘制技能栏"""
        bar_y = SCREEN_HEIGHT - 80
        bar_height = 70
        
        # 技能栏背景
        bar_surface = pygame.Surface((SCREEN_WIDTH, bar_height), pygame.SRCALPHA)
        bar_surface.fill((0, 0, 0, 150))
        self.screen.blit(bar_surface, (0, bar_y))
        
        # 显示技能
        skill_keys = ["light_attack", "heavy_attack", "triple_slash", "draw_sword", "rising_dragon", "phantom_sword"]
        skill_key_labels = ["J", "K", "U", "I", "O", "P"]
        
        skill_width = 60
        skill_height = 60
        skill_spacing = 10
        start_x = (SCREEN_WIDTH - (len(skill_keys) * (skill_width + skill_spacing))) // 2
        
        for i, (skill_key, key_label) in enumerate(zip(skill_keys, skill_key_labels)):
            skill = skill_tree.get_skill(skill_key)
            if not skill:
                continue
            
            skill_x = start_x + i * (skill_width + skill_spacing)
            skill_y = bar_y + 5
            
            # 技能框
            skill_rect = pygame.Rect(skill_x, skill_y, skill_width, skill_height)
            
            # 技能可用性
            if skill.can_use(player.mp):
                bg_color = (50, 50, 50)
            else:
                bg_color = (30, 30, 30)
            
            pygame.draw.rect(self.screen, bg_color, skill_rect)
            pygame.draw.rect(self.screen, WHITE, skill_rect, 2)
            
            # 冷却进度
            if skill.cooldown_timer > 0:
                cooldown_ratio = skill.cooldown_timer / skill.get_cooldown()
                cooldown_height = int(skill_height * cooldown_ratio)
                cooldown_rect = pygame.Rect(skill_x, skill_y + skill_height - cooldown_height, 
                                           skill_width, cooldown_height)
                cooldown_surface = pygame.Surface((skill_width, cooldown_height), pygame.SRCALPHA)
                cooldown_surface.fill((0, 0, 0, 150))
                self.screen.blit(cooldown_surface, (skill_x, skill_y + skill_height - cooldown_height))
            
            # 快捷键标签
            key_text = self.font_small.render(key_label, True, WHITE)
            key_rect = key_text.get_rect(center=(skill_x + skill_width // 2, skill_y + skill_height - 15))
            self.screen.blit(key_text, key_rect)
            
            # 技能名称（简化显示）
            name_text = self.font_small.render(skill.name[:2], True, WHITE)
            name_rect = name_text.get_rect(center=(skill_x + skill_width // 2, skill_y + 15))
            self.screen.blit(name_text, name_rect)
    
    def _draw_player_info(self, player: Player, round_num: int, room_progress: tuple):
        """绘制玩家信息（显示回合数）"""
        info_x = 10
        info_y = 75
        
        # 等级和经验
        level_text = self.font_small.render(f"Lv.{player.level}", True, WHITE)
        self.screen.blit(level_text, (info_x, info_y))
        
        # 经验条
        exp_bar_width = 200
        exp_bar_height = 8
        exp_bar_x = info_x
        exp_bar_y = info_y + 25
        
        exp_ratio = player.exp / player.exp_to_next if player.exp_to_next > 0 else 0
        pygame.draw.rect(self.screen, (30, 30, 30), (exp_bar_x, exp_bar_y, exp_bar_width, exp_bar_height))
        pygame.draw.rect(self.screen, CYAN, (exp_bar_x, exp_bar_y, int(exp_bar_width * exp_ratio), exp_bar_height))
        pygame.draw.rect(self.screen, WHITE, (exp_bar_x, exp_bar_y, exp_bar_width, exp_bar_height), 1)
        
        exp_text = self.font_small.render(f"EXP: {player.exp}/{player.exp_to_next}", True, WHITE)
        self.screen.blit(exp_text, (exp_bar_x, exp_bar_y + 10))
        
        # 金币
        gold_text = self.font_small.render(f"Gold: {player.gold}", True, YELLOW)
        self.screen.blit(gold_text, (info_x, info_y + 35))
        
        # 回合信息
        round_text = self.font_medium.render(f"回合: {round_num}", True, YELLOW)
        self.screen.blit(round_text, (info_x, info_y + 55))

