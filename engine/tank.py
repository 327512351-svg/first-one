"""
坦克类 - 支持多人游戏
"""
import pygame
import math
from engine.config import *


class Tank:
    """坦克类"""
    
    def __init__(self, x: float, y: float, player_id: int, is_ai: bool = False):
        """
        初始化坦克
        :param x: X坐标
        :param y: Y坐标
        :param player_id: 玩家ID (0-3)，None表示AI
        :param is_ai: 是否为AI控制
        """
        self.x = float(x)
        self.y = float(y)
        self.player_id = player_id
        self.is_ai = is_ai
        self.angle = 0.0  # 角度（度）
        self.speed = TANK_SPEED
        self.health = TANK_MAX_HEALTH
        self.max_health = TANK_MAX_HEALTH
        self.size = TANK_SIZE
        self.reload_time = 0
        self.reload_delay = TANK_RELOAD_DELAY
        
        # 根据玩家ID设置颜色
        if player_id is not None and 0 <= player_id < len(PLAYER_COLORS):
            self.color = PLAYER_COLORS[player_id]
        else:
            self.color = GRAY  # AI使用灰色
        
        # 重生相关
        self.is_alive = True
        self.respawn_timer = 0
    
    def move_forward(self):
        """前进（保持向后兼容）"""
        if not self.is_alive:
            return
        self.move_in_direction(self.angle)
    
    def move_backward(self):
        """后退（保持向后兼容）"""
        if not self.is_alive:
            return
        opposite_angle = (self.angle + 180) % 360
        self.move_in_direction(opposite_angle)
    
    def move_in_direction(self, angle: float):
        """按指定角度移动"""
        if not self.is_alive:
            return
        rad = math.radians(angle)
        new_x = self.x + self.speed * math.sin(rad)
        new_y = self.y - self.speed * math.cos(rad)
        
        # 边界检测
        if 0 <= new_x <= SCREEN_WIDTH - self.size and 0 <= new_y <= SCREEN_HEIGHT - self.size:
            self.x = new_x
            self.y = new_y
    
    def move_up(self):
        """向上移动（同时设置方向为向上）"""
        if not self.is_alive:
            return
        self.angle = 0  # 0度 = 向上
        new_y = self.y - self.speed
        if 0 <= new_y <= SCREEN_HEIGHT - self.size:
            self.y = new_y
    
    def move_down(self):
        """向下移动（同时设置方向为向下）"""
        if not self.is_alive:
            return
        self.angle = 180  # 180度 = 向下
        new_y = self.y + self.speed
        if 0 <= new_y <= SCREEN_HEIGHT - self.size:
            self.y = new_y
    
    def move_left(self):
        """向左移动（同时设置方向为向左）"""
        if not self.is_alive:
            return
        self.angle = 270  # 270度 = 向左
        new_x = self.x - self.speed
        if 0 <= new_x <= SCREEN_WIDTH - self.size:
            self.x = new_x
    
    def move_right(self):
        """向右移动（同时设置方向为向右）"""
        if not self.is_alive:
            return
        self.angle = 90  # 90度 = 向右
        new_x = self.x + self.speed
        if 0 <= new_x <= SCREEN_WIDTH - self.size:
            self.x = new_x
    
    def rotate_left(self, delta: float = 3.0):
        """左转（保持向后兼容，用于AI）"""
        self.angle -= delta
        self.angle = self.angle % 360
    
    def rotate_right(self, delta: float = 3.0):
        """右转（保持向后兼容，用于AI）"""
        self.angle += delta
        self.angle = self.angle % 360
    
    def can_shoot(self) -> bool:
        """检查是否可以射击"""
        return self.reload_time <= 0 and self.is_alive
    
    def shoot(self):
        """射击，返回子弹对象或None"""
        if not self.can_shoot():
            return None
        
        self.reload_time = self.reload_delay
        rad = math.radians(self.angle)
        bullet_x = self.x + self.size // 2 + (self.size // 2 + 5) * math.sin(rad)
        bullet_y = self.y + self.size // 2 - (self.size // 2 + 5) * math.cos(rad)
        
        from engine.bullet import Bullet
        return Bullet(bullet_x, bullet_y, self.angle, self.player_id)
    
    def update(self):
        """更新坦克状态"""
        if self.reload_time > 0:
            self.reload_time -= 1
        
        if not self.is_alive:
            self.respawn_timer -= 1
            if self.respawn_timer <= 0:
                self.respawn()
    
    def respawn(self, x: float = None, y: float = None):
        """重生"""
        self.is_alive = True
        self.health = self.max_health
        self.reload_time = 0
        
        if x is not None:
            self.x = x
        if y is not None:
            self.y = y
    
    def take_damage(self, damage: int = 1) -> bool:
        """
        受到伤害
        :param damage: 伤害值
        :return: 是否死亡
        """
        if not self.is_alive:
            return False
        
        self.health -= damage
        if self.health <= 0:
            self.health = 0
            self.is_alive = False
            self.respawn_timer = RESPAWN_TIME
            return True
        return False
    
    def get_rect(self) -> pygame.Rect:
        """获取碰撞矩形"""
        return pygame.Rect(int(self.x), int(self.y), self.size, self.size)
    
    def get_state(self) -> dict:
        """获取坦克状态（用于网络同步）"""
        return {
            "x": self.x,
            "y": self.y,
            "angle": self.angle,
            "health": self.health,
            "is_alive": self.is_alive,
            "player_id": self.player_id
        }
    
    def set_state(self, state: dict):
        """设置坦克状态（用于网络同步）"""
        self.x = state.get("x", self.x)
        self.y = state.get("y", self.y)
        self.angle = state.get("angle", self.angle)
        self.health = state.get("health", self.health)
        self.is_alive = state.get("is_alive", self.is_alive)
    
    def draw(self, screen: pygame.Surface):
        """绘制坦克"""
        if not self.is_alive:
            return
        
        center_x = self.x + self.size // 2
        center_y = self.y + self.size // 2
        tank_rect = pygame.Rect(int(self.x), int(self.y), self.size, self.size)
        
        # 绘制3D效果的坦克主体
        # 底部阴影层（更深）
        bottom_color = tuple(max(0, c - 50) for c in self.color)
        bottom_rect = pygame.Rect(int(self.x) + 2, int(self.y) + 2, self.size, self.size)
        pygame.draw.rect(screen, bottom_color, bottom_rect)
        
        # 主体颜色
        pygame.draw.rect(screen, self.color, tank_rect)
        
        # 顶部高光层（渐变效果）
        highlight_surface = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        highlight_rect = pygame.Rect(0, 0, self.size, self.size)
        
        # 创建渐变高光
        for i in range(self.size // 2):
            alpha = int(100 * (1 - i / (self.size // 2)))
            lighter_color = tuple(min(255, c + 40) for c in self.color) + (alpha,)
            pygame.draw.rect(highlight_surface, lighter_color, 
                           (i, i, self.size - i * 2, self.size // 2 - i))
        
        screen.blit(highlight_surface, tank_rect)
        
        # 边框（带高光）
        pygame.draw.rect(screen, BLACK, tank_rect, 2)
        # 顶部边框高光
        pygame.draw.line(screen, tuple(min(255, c + 60) for c in self.color),
                        (tank_rect.left + 2, tank_rect.top + 2),
                        (tank_rect.right - 2, tank_rect.top + 2), 1)
        
        # 绘制炮管（带3D效果）
        rad = math.radians(self.angle)
        barrel_length = self.size // 2 + 15
        barrel_width = 6
        
        # 炮管起点和终点
        start_x = center_x + (self.size // 2 - 2) * math.sin(rad)
        start_y = center_y - (self.size // 2 - 2) * math.cos(rad)
        end_x = center_x + barrel_length * math.sin(rad)
        end_y = center_y - barrel_length * math.cos(rad)
        
        # 炮管阴影
        pygame.draw.line(screen, (0, 0, 0, 150), 
                        (start_x + 1, start_y + 1), 
                        (end_x + 1, end_y + 1), barrel_width + 1)
        
        # 炮管主体
        pygame.draw.line(screen, (60, 60, 60), (start_x, start_y), (end_x, end_y), barrel_width)
        
        # 炮管高光
        highlight_start_x = start_x - math.cos(rad) * 2
        highlight_start_y = start_y - math.sin(rad) * 2
        highlight_end_x = end_x - math.cos(rad) * 2
        highlight_end_y = end_y - math.sin(rad) * 2
        pygame.draw.line(screen, (150, 150, 150), 
                        (highlight_start_x, highlight_start_y),
                        (highlight_end_x, highlight_end_y), 2)
        
        # 炮口
        pygame.draw.circle(screen, (40, 40, 40), (int(end_x), int(end_y)), 4)
        pygame.draw.circle(screen, (80, 80, 80), (int(end_x), int(end_y)), 2)
        
        # 绘制生命值条（改进样式）
        if self.health < self.max_health:
            bar_width = self.size
            bar_height = 6
            bar_x = self.x
            bar_y = self.y - 12
            
            # 背景（带阴影）
            pygame.draw.rect(screen, (0, 0, 0, 150), 
                           (bar_x - 2, bar_y - 1, bar_width + 4, bar_height + 2))
            pygame.draw.rect(screen, (40, 0, 0), (bar_x, bar_y, bar_width, bar_height))
            
            # 生命值（渐变效果）
            health_ratio = self.health / self.max_health
            health_width = int(bar_width * health_ratio)
            if health_width > 0:
                # 根据生命值改变颜色
                if health_ratio > 0.6:
                    bar_color = GREEN
                elif health_ratio > 0.3:
                    bar_color = YELLOW
                else:
                    bar_color = RED
                
                pygame.draw.rect(screen, bar_color, (bar_x, bar_y, health_width, bar_height))
                # 高光
                pygame.draw.line(screen, tuple(min(255, c + 50) for c in bar_color),
                               (bar_x, bar_y), (bar_x + health_width, bar_y), 1)
            
            # 边框
            pygame.draw.rect(screen, WHITE, (bar_x - 2, bar_y - 1, bar_width + 4, bar_height + 2), 1)
        
        # 绘制玩家ID标识（改进样式）
        if self.player_id is not None:
            try:
                from ui.font_utils import get_font
                font = get_font(18)
            except ImportError:
                font = pygame.font.Font(None, 18)
            
            id_text = font.render(f"P{self.player_id + 1}", True, WHITE)
            text_rect = id_text.get_rect(center=(center_x, center_y))
            
            # 添加半透明背景
            bg_surface = pygame.Surface((text_rect.width + 8, text_rect.height + 4), pygame.SRCALPHA)
            pygame.draw.rect(bg_surface, (0, 0, 0, 180), bg_surface.get_rect())
            pygame.draw.rect(bg_surface, (255, 255, 255, 100), bg_surface.get_rect(), 1)
            screen.blit(bg_surface, (text_rect.x - 4, text_rect.y - 2))
            screen.blit(id_text, text_rect)

