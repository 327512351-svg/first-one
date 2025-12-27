"""
游戏内HUD（抬头显示）
"""
import pygame  # type: ignore
from engine.config import *
from ui.font_utils import get_font


class HUD:
    """HUD类"""
    
    def __init__(self, screen: pygame.Surface, local_player_id: int):
        self.screen = screen
        self.local_player_id = local_player_id
        self.font_large = get_font(48)
        self.font_medium = get_font(36)
        self.font_small = get_font(24)
    
    def draw(self, tanks: dict, game_over: bool = False, winner_id: int = None):
        """
        绘制HUD
        :param tanks: 坦克字典 {player_id: Tank}
        :param game_over: 是否游戏结束
        :param winner_id: 获胜者ID
        """
        # 绘制本地玩家信息
        if self.local_player_id in tanks:
            tank = tanks[self.local_player_id]
            self._draw_player_info(tank)
        
        # 绘制其他玩家信息
        self._draw_other_players(tanks)
        
        # 游戏结束画面
        if game_over:
            self._draw_game_over(winner_id)
    
    def _draw_player_info(self, tank):
        """绘制本地玩家信息"""
        x = 20
        y = 20
        
        # 创建半透明背景面板
        panel_width = 240
        panel_height = 120
        panel_surface = pygame.Surface((panel_width, panel_height), pygame.SRCALPHA)
        pygame.draw.rect(panel_surface, (0, 0, 0, 180), panel_surface.get_rect(), border_radius=8)
        pygame.draw.rect(panel_surface, (255, 255, 255, 50), panel_surface.get_rect(), 2, border_radius=8)
        self.screen.blit(panel_surface, (x - 10, y - 10))
        
        # 玩家标识（带颜色）
        player_color = PLAYER_COLORS[tank.player_id] if 0 <= tank.player_id < len(PLAYER_COLORS) else WHITE
        player_text = self.font_medium.render(f"玩家 {tank.player_id + 1}", True, player_color)
        # 添加文字阴影
        shadow_text = self.font_medium.render(f"玩家 {tank.player_id + 1}", True, BLACK)
        self.screen.blit(shadow_text, (x + 2, y + 2))
        self.screen.blit(player_text, (x, y))
        y += 45
        
        # 生命值文字
        health_text = self.font_small.render(f"生命: {tank.health}/{tank.max_health}", True, WHITE)
        shadow_health = self.font_small.render(f"生命: {tank.health}/{tank.max_health}", True, BLACK)
        self.screen.blit(shadow_health, (x + 1, y + 1))
        self.screen.blit(health_text, (x, y))
        y += 30
        
        # 生命值条（改进样式）
        bar_width = 200
        bar_height = 22
        bar_x = x
        bar_y = y
        
        # 背景（带阴影）
        pygame.draw.rect(self.screen, (0, 0, 0, 200), 
                        (bar_x - 3, bar_y - 1, bar_width + 6, bar_height + 2))
        pygame.draw.rect(self.screen, (60, 0, 0), (bar_x, bar_y, bar_width, bar_height))
        
        # 生命值（渐变效果）
        health_ratio = tank.health / tank.max_health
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
            # 高光
            pygame.draw.line(self.screen, tuple(min(255, c + 60) for c in bar_color),
                           (bar_x, bar_y + 2), (bar_x + health_width, bar_y + 2), 2)
        
        # 边框
        pygame.draw.rect(self.screen, WHITE, (bar_x - 3, bar_y - 1, bar_width + 6, bar_height + 2), 2)
        
        # 状态
        if not tank.is_alive:
            respawn_text = self.font_small.render(f"重生中... {tank.respawn_timer // 60 + 1}秒", True, YELLOW)
            shadow_respawn = self.font_small.render(f"重生中... {tank.respawn_timer // 60 + 1}秒", True, BLACK)
            self.screen.blit(shadow_respawn, (x + 1, bar_y + bar_height + 11))
            self.screen.blit(respawn_text, (x, bar_y + bar_height + 10))
    
    def _draw_other_players(self, tanks: dict):
        """绘制其他玩家信息"""
        x = SCREEN_WIDTH - 220
        y = 20
        
        # 创建右侧面板背景
        other_players = [t for t in tanks.values() if t.player_id != self.local_player_id]
        panel_height = len(other_players) * 50 + 20
        if panel_height > 0:
            panel_surface = pygame.Surface((200, panel_height), pygame.SRCALPHA)
            pygame.draw.rect(panel_surface, (0, 0, 0, 150), panel_surface.get_rect())
            pygame.draw.rect(panel_surface, (255, 255, 255, 30), panel_surface.get_rect(), 2)
            self.screen.blit(panel_surface, (x - 10, y - 10))
        
        for player_id, tank in tanks.items():
            if player_id == self.local_player_id:
                continue
            
            # 玩家标识（带阴影）
            color = PLAYER_COLORS[player_id] if 0 <= player_id < len(PLAYER_COLORS) else WHITE
            player_text = self.font_small.render(f"P{player_id + 1}", True, color)
            shadow_text = self.font_small.render(f"P{player_id + 1}", True, BLACK)
            self.screen.blit(shadow_text, (x + 1, y + 1))
            self.screen.blit(player_text, (x, y))
            y += 25
            
            # 生命值条（改进样式）
            bar_width = 150
            bar_height = 16
            health_ratio = tank.health / tank.max_health
            
            # 背景
            pygame.draw.rect(self.screen, (0, 0, 0, 200), (x - 2, y - 1, bar_width + 4, bar_height + 2))
            pygame.draw.rect(self.screen, (40, 0, 0), (x, y, bar_width, bar_height))
            
            # 生命值
            health_width = int(bar_width * health_ratio)
            if health_width > 0:
                # 根据生命值改变颜色
                if health_ratio > 0.6:
                    bar_color = GREEN
                elif health_ratio > 0.3:
                    bar_color = YELLOW
                else:
                    bar_color = RED
                
                pygame.draw.rect(self.screen, bar_color, (x, y, health_width, bar_height))
                # 高光
                pygame.draw.line(self.screen, tuple(min(255, c + 50) for c in bar_color),
                               (x, y + 1), (x + health_width, y + 1), 1)
            
            pygame.draw.rect(self.screen, WHITE, (x - 2, y - 1, bar_width + 4, bar_height + 2), 1)
            
            # 状态
            if not tank.is_alive:
                status_text = self.font_small.render("已摧毁", True, RED)
                shadow_status = self.font_small.render("已摧毁", True, BLACK)
                self.screen.blit(shadow_status, (x + bar_width + 11, y + 1))
                self.screen.blit(status_text, (x + bar_width + 10, y))
            
            y += 35
    
    def _draw_game_over(self, winner_id: int):
        """绘制游戏结束画面"""
        # 半透明覆盖层
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        # 游戏结束文字
        if winner_id is not None:
            if winner_id == self.local_player_id:
                text = "你赢了！"
                color = GREEN
            else:
                text = f"玩家 {winner_id + 1} 获胜！"
                color = YELLOW
        else:
            text = "游戏结束"
            color = RED
        
        game_over_text = self.font_large.render(text, True, color)
        text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(game_over_text, text_rect)
        
        # 提示
        hint_text = self.font_medium.render("按ESC返回主菜单", True, WHITE)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(hint_text, hint_rect)

