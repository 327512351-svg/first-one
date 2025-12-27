"""
墙壁类 - 障碍物
"""
import pygame  # type: ignore
from engine.config import *


class Wall:
    """墙壁类"""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        """
        初始化墙壁
        :param x: X坐标
        :param y: Y坐标
        :param width: 宽度
        :param height: 高度
        """
        self.rect = pygame.Rect(x, y, width, height)
    
    def get_rect(self) -> pygame.Rect:
        """获取碰撞矩形"""
        return self.rect
    
    def draw(self, screen: pygame.Surface):
        """绘制墙壁"""
        # 绘制阴影
        shadow_offset = 3
        shadow_rect = pygame.Rect(
            self.rect.x + shadow_offset,
            self.rect.y + shadow_offset,
            self.rect.width,
            self.rect.height
        )
        shadow_surface = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        pygame.draw.rect(shadow_surface, (0, 0, 0, 100), shadow_surface.get_rect())
        screen.blit(shadow_surface, shadow_rect)
        
        # 主体（带3D效果）
        # 底部（更深）
        bottom_color = (100, 50, 0)
        pygame.draw.rect(screen, bottom_color, self.rect)
        
        # 顶部高光
        highlight_rect = pygame.Rect(
            self.rect.x,
            self.rect.y,
            self.rect.width,
            self.rect.height // 3
        )
        highlight_color = (160, 90, 40)
        pygame.draw.rect(screen, highlight_color, highlight_rect)
        
        # 渐变效果
        for i in range(highlight_rect.height):
            alpha = int(255 * (1 - i / highlight_rect.height))
            color = tuple(
                int(bottom_color[j] + (highlight_color[j] - bottom_color[j]) * (1 - i / highlight_rect.height))
                for j in range(3)
            )
            pygame.draw.line(screen, color,
                           (self.rect.x, self.rect.y + i),
                           (self.rect.x + self.rect.width, self.rect.y + i))
        
        # 边框（带高光）
        pygame.draw.rect(screen, BLACK, self.rect, 2)
        # 顶部边框高光
        pygame.draw.line(screen, (200, 150, 100),
                        (self.rect.left + 1, self.rect.top + 1),
                        (self.rect.right - 1, self.rect.top + 1), 1)
        
        # 添加砖块纹理效果
        brick_size = 12
        for x in range(0, self.rect.width, brick_size):
            for y in range(0, self.rect.height, brick_size):
                brick_x = self.rect.x + x
                brick_y = self.rect.y + y
                
                # 砖块边框
                brick_rect = pygame.Rect(brick_x, brick_y, 
                                       min(brick_size, self.rect.width - x),
                                       min(brick_size, self.rect.height - y))
                pygame.draw.rect(screen, (80, 40, 0), brick_rect, 1)
                
                # 砖块高光（左上角）
                if brick_rect.width > 2 and brick_rect.height > 2:
                    pygame.draw.line(screen, (180, 120, 60),
                                   (brick_x + 1, brick_y + 1),
                                   (brick_x + min(4, brick_rect.width - 1), brick_y + 1), 1)
                    pygame.draw.line(screen, (180, 120, 60),
                                   (brick_x + 1, brick_y + 1),
                                   (brick_x + 1, brick_y + min(4, brick_rect.height - 1)), 1)

