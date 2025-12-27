"""
格斗游戏HUD界面
显示生命值、能量条、倒计时等
"""
import pygame  # type: ignore
from engine.config import *
from ui.font_utils import get_font


class FightingHUD:
    """格斗游戏HUD类"""
    
    def __init__(self, screen: pygame.Surface, local_player_id: int):
        """
        初始化HUD
        :param screen: 屏幕表面
        :param local_player_id: 本地玩家ID
        """
        self.screen = screen
        self.local_player_id = local_player_id
        self.font_large = get_font(48)
        self.font_medium = get_font(36)
        self.font_small = get_font(24)
    
    def draw(self, fighters: dict, game_over: bool, winner_id: int, game_timer: int):
        """
        绘制HUD
        :param fighters: 角色字典 {player_id: Fighter}
        :param game_over: 游戏是否结束
        :param winner_id: 获胜者ID
        :param game_timer: 游戏倒计时（帧数）
        """
        if len(fighters) < 2:
            return
        
        # 获取两个玩家
        player1_id = 0
        player2_id = 1
        fighter1 = fighters.get(player1_id)
        fighter2 = fighters.get(player2_id)
        
        if not fighter1 or not fighter2:
            return
        
        # 绘制顶部HUD背景
        hud_height = 100
        hud_rect = pygame.Rect(0, 0, SCREEN_WIDTH, hud_height)
        hud_surface = pygame.Surface((SCREEN_WIDTH, hud_height), pygame.SRCALPHA)
        pygame.draw.rect(hud_surface, (0, 0, 0, 200), hud_surface.get_rect())
        self.screen.blit(hud_surface, hud_rect)
        
        # 绘制玩家1信息（左侧）
        self._draw_player_info(fighter1, player1_id, 20, 10, True)
        
        # 绘制玩家2信息（右侧）
        self._draw_player_info(fighter2, player2_id, SCREEN_WIDTH - 320, 10, False)
        
        # 绘制倒计时（中央）
        seconds = game_timer // FPS
        timer_text = self.font_large.render(f"{seconds:02d}", True, WHITE)
        timer_rect = timer_text.get_rect(center=(SCREEN_WIDTH // 2, 50))
        self.screen.blit(timer_text, timer_rect)
        
        # 绘制游戏结束画面
        if game_over:
            self._draw_game_over(winner_id)
    
    def _draw_player_info(self, fighter, player_id: int, x: int, y: int, is_left: bool):
        """绘制玩家信息"""
        # 玩家名称
        name_text = self.font_small.render(f"P{player_id + 1}", True, PLAYER_COLORS[player_id])
        self.screen.blit(name_text, (x, y))
        
        # 生命值条
        bar_width = 300
        bar_height = 25
        bar_x = x
        bar_y = y + 30
        
        # 生命值条背景
        pygame.draw.rect(self.screen, (40, 0, 0), (bar_x, bar_y, bar_width, bar_height))
        
        # 生命值条
        health_ratio = fighter.health / fighter.max_health
        health_width = int(bar_width * health_ratio)
        if health_width > 0:
            # 根据生命值改变颜色
            if health_ratio > 0.6:
                bar_color = GREEN
            elif health_ratio > 0.3:
                bar_color = YELLOW
            else:
                bar_color = RED
            
            pygame.draw.rect(self.screen, bar_color, (bar_x, bar_y, health_width, bar_height))
        
        # 生命值条边框
        pygame.draw.rect(self.screen, WHITE, (bar_x, bar_y, bar_width, bar_height), 2)
        
        # 生命值文字
        health_text = self.font_small.render(f"{fighter.health}/{fighter.max_health}", True, WHITE)
        health_text_rect = health_text.get_rect(center=(bar_x + bar_width // 2, bar_y + bar_height // 2))
        self.screen.blit(health_text, health_text_rect)
        
        # 能量条
        energy_bar_y = bar_y + bar_height + 5
        energy_bar_height = 15
        
        # 能量条背景
        pygame.draw.rect(self.screen, (20, 20, 40), (bar_x, energy_bar_y, bar_width, energy_bar_height))
        
        # 能量条
        energy_ratio = fighter.energy / fighter.max_energy
        energy_width = int(bar_width * energy_ratio)
        if energy_width > 0:
            pygame.draw.rect(self.screen, CYAN, (bar_x, energy_bar_y, energy_width, energy_bar_height))
        
        # 能量条边框
        pygame.draw.rect(self.screen, WHITE, (bar_x, energy_bar_y, bar_width, energy_bar_height), 1)
        
        # 防御条（如果正在防御）
        if fighter.defending:
            defense_bar_y = energy_bar_y + energy_bar_height + 3
            defense_bar_height = 8
            
            # 防御条背景
            pygame.draw.rect(self.screen, (40, 40, 20), (bar_x, defense_bar_y, bar_width, defense_bar_height))
            
            # 防御条
            defense_ratio = fighter.defense_bar / 100
            defense_width = int(bar_width * defense_ratio)
            if defense_width > 0:
                pygame.draw.rect(self.screen, YELLOW, (bar_x, defense_bar_y, defense_width, defense_bar_height))
            
            # 防御条边框
            pygame.draw.rect(self.screen, WHITE, (bar_x, defense_bar_y, bar_width, defense_bar_height), 1)
    
    def _draw_game_over(self, winner_id: int):
        """绘制游戏结束画面"""
        # 半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        # 游戏结束文字
        if winner_id is not None:
            winner_text = self.font_large.render(f"Player {winner_id + 1} Wins!", True, PLAYER_COLORS[winner_id])
        else:
            winner_text = self.font_large.render("Draw!", True, YELLOW)
        
        winner_rect = winner_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(winner_text, winner_rect)
        
        # 提示文字
        hint_text = self.font_medium.render("Press ESC to return to menu", True, WHITE)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(hint_text, hint_rect)

