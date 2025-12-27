"""
子弹类 - 支持多人游戏
"""
import pygame  # type: ignore
import math
from engine.config import *


class Bullet:
    """子弹类"""
    
    def __init__(self, x: float, y: float, angle: float, owner_id: int, bullet_id: int = None):
        """
        初始化子弹
        :param x: X坐标
        :param y: Y坐标
        :param angle: 角度（度）
        :param owner_id: 发射者ID
        :param bullet_id: 子弹ID（用于网络同步）
        """
        self.x = float(x)
        self.y = float(y)
        self.angle = angle
        self.owner_id = owner_id
        self.bullet_id = bullet_id
        self.speed = BULLET_SPEED
        self.size = BULLET_SIZE
        
        # 计算速度向量
        rad = math.radians(angle)
        self.vx = self.speed * math.sin(rad)
        self.vy = -self.speed * math.cos(rad)
        
        # 根据所有者设置颜色
        if owner_id is not None and 0 <= owner_id < len(PLAYER_COLORS):
            self.color = PLAYER_COLORS[owner_id]
        else:
            self.color = YELLOW
    
    def update(self):
        """更新子弹位置"""
        self.x += self.vx
        self.y += self.vy
    
    def is_off_screen(self) -> bool:
        """检查是否超出屏幕"""
        margin = self.size * 2
        return (self.x < -margin or self.x > SCREEN_WIDTH + margin or 
                self.y < -margin or self.y > SCREEN_HEIGHT + margin)
    
    def get_rect(self) -> pygame.Rect:
        """获取碰撞矩形"""
        return pygame.Rect(int(self.x - self.size), int(self.y - self.size),
                          self.size * 2, self.size * 2)
    
    def get_state(self) -> dict:
        """获取子弹状态（用于网络同步）"""
        return {
            "x": self.x,
            "y": self.y,
            "angle": self.angle,
            "owner_id": self.owner_id,
            "bullet_id": self.bullet_id
        }
    
    def set_state(self, state: dict):
        """设置子弹状态（用于网络同步）"""
        self.x = state.get("x", self.x)
        self.y = state.get("y", self.y)
        self.angle = state.get("angle", self.angle)
        # 重新计算速度向量
        rad = math.radians(self.angle)
        self.vx = self.speed * math.sin(rad)
        self.vy = -self.speed * math.cos(rad)
    
    def draw(self, screen: pygame.Surface):
        """绘制子弹"""
        import math
        
        # 绘制多层发光效果（更强烈的光晕）
        glow_layers = [
            (self.size + 6, 60),  # 外层，较淡
            (self.size + 3, 120),  # 中层
            (self.size + 1, 180),  # 内层，较亮
        ]
        
        for glow_size, alpha in glow_layers:
            glow_surface = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
            glow_color = (*self.color[:3], alpha)
            pygame.draw.circle(glow_surface, glow_color, (glow_size, glow_size), glow_size)
            screen.blit(glow_surface, (self.x - glow_size, self.y - glow_size))
        
        # 绘制子弹主体（带渐变）
        bullet_surface = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        center = self.size
        
        # 主体
        pygame.draw.circle(bullet_surface, self.color, (center, center), self.size)
        
        # 高光（顶部）
        highlight_color = tuple(min(255, c + 80) for c in self.color)
        highlight_pos = (center - self.size // 3, center - self.size // 3)
        pygame.draw.circle(bullet_surface, highlight_color, highlight_pos, self.size // 2)
        
        # 核心（最亮）
        core_color = WHITE
        pygame.draw.circle(bullet_surface, core_color, highlight_pos, self.size // 4)
        
        screen.blit(bullet_surface, (self.x - self.size, self.y - self.size))
        
        # 绘制尾迹（根据速度方向）
        if hasattr(self, 'vx') and hasattr(self, 'vy'):
            trail_length = 8
            trail_start_x = self.x - self.vx * trail_length / self.speed
            trail_start_y = self.y - self.vy * trail_length / self.speed
            
            # 创建尾迹渐变
            for i in range(trail_length):
                t = i / trail_length
                trail_x = trail_start_x + self.vx * t / self.speed
                trail_y = trail_start_y + self.vy * t / self.speed
                trail_alpha = int(100 * (1 - t))
                trail_size = int(self.size * (1 - t * 0.5))
                
                if trail_size > 0:
                    trail_surface = pygame.Surface((trail_size * 2, trail_size * 2), pygame.SRCALPHA)
                    trail_color = (*self.color[:3], trail_alpha)
                    pygame.draw.circle(trail_surface, trail_color, (trail_size, trail_size), trail_size)
                    screen.blit(trail_surface, (trail_x - trail_size, trail_y - trail_size))

