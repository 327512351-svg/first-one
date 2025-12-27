"""
游戏世界管理类 - 管理所有游戏对象和逻辑
"""
import pygame  # type: ignore
import random
import math
from typing import Dict, List, Optional
from engine.config import *
from engine.tank import Tank
from engine.bullet import Bullet
from engine.wall import Wall


class GameWorld:
    """游戏世界类"""
    
    def __init__(self):
        """初始化游戏世界"""
        self.tanks: Dict[int, Tank] = {}  # player_id -> Tank
        self.bullets: List[Bullet] = []
        self.walls: List[Wall] = []
        self.next_bullet_id = 0
        
        # 游戏状态
        self.game_started = False
        self.game_over = False
        self.winner_id = None
        
        # 创建地图
        self.create_walls()
    
    def create_walls(self):
        """创建地图障碍物"""
        # 根据新的屏幕尺寸调整墙壁位置
        wall_positions = [
            # 左上区域
            (150, 100, 100, 20),
            (200, 150, 20, 80),
            # 右上区域
            (SCREEN_WIDTH - 250, 100, 100, 20),
            (SCREEN_WIDTH - 220, 150, 20, 80),
            # 左下区域
            (150, SCREEN_HEIGHT - 200, 100, 20),
            (200, SCREEN_HEIGHT - 180, 20, 80),
            # 右下区域
            (SCREEN_WIDTH - 250, SCREEN_HEIGHT - 200, 100, 20),
            (SCREEN_WIDTH - 220, SCREEN_HEIGHT - 180, 20, 80),
            # 中央区域
            (SCREEN_WIDTH // 2 - 60, SCREEN_HEIGHT // 2 - 60, 120, 20),
            (SCREEN_WIDTH // 2 - 60, SCREEN_HEIGHT // 2 + 40, 120, 20),
            (SCREEN_WIDTH // 2 - 60, SCREEN_HEIGHT // 2 - 40, 20, 80),
            (SCREEN_WIDTH // 2 + 40, SCREEN_HEIGHT // 2 - 40, 20, 80),
            # 随机障碍
            (400, 200, 80, 20),
            (600, 400, 20, 100),
            (300, 500, 100, 20),
        ]
        
        for x, y, w, h in wall_positions:
            self.walls.append(Wall(x, y, w, h))
    
    def add_tank(self, player_id: int, x: float = None, y: float = None) -> Tank:
        """添加坦克"""
        if x is None or y is None:
            # 根据玩家ID设置初始位置
            spawn_positions = [
                (100, 100),  # 玩家1 - 左上
                (SCREEN_WIDTH - 100, 100),  # 玩家2 - 右上
                (100, SCREEN_HEIGHT - 100),  # 玩家3 - 左下
                (SCREEN_WIDTH - 100, SCREEN_HEIGHT - 100),  # 玩家4 - 右下
            ]
            if 0 <= player_id < len(spawn_positions):
                x, y = spawn_positions[player_id]
            else:
                x = SCREEN_WIDTH // 2
                y = SCREEN_HEIGHT // 2
        
        tank = Tank(x, y, player_id, is_ai=False)
        self.tanks[player_id] = tank
        return tank
    
    def remove_tank(self, player_id: int):
        """移除坦克"""
        if player_id in self.tanks:
            del self.tanks[player_id]
    
    def add_bullet(self, bullet: Bullet):
        """添加子弹"""
        if bullet.bullet_id is None:
            bullet.bullet_id = self.next_bullet_id
            self.next_bullet_id += 1
        self.bullets.append(bullet)
    
    def update(self):
        """更新游戏世界"""
        if not self.game_started or self.game_over:
            return
        
        # 更新所有坦克
        for tank in self.tanks.values():
            tank.update()
        
        # 更新所有子弹
        for bullet in self.bullets[:]:
            bullet.update()
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
        
        # 处理碰撞
        self.handle_collisions()
        
        # 检查游戏结束条件
        self.check_game_over()
    
    def handle_collisions(self):
        """处理碰撞检测"""
        # 子弹与墙壁碰撞
        for bullet in self.bullets[:]:
            for wall in self.walls:
                if bullet.get_rect().colliderect(wall.get_rect()):
                    self.bullets.remove(bullet)
                    break
        
        # 子弹与坦克碰撞
        for bullet in self.bullets[:]:
            for player_id, tank in self.tanks.items():
                # 不能击中自己
                if bullet.owner_id == player_id:
                    continue
                
                if tank.is_alive and bullet.get_rect().colliderect(tank.get_rect()):
                    # 坦克受到伤害
                    if tank.take_damage():
                        # 坦克被摧毁
                        pass
                    
                    # 移除子弹
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    break
        
        # 坦克与墙壁碰撞
        for tank in self.tanks.values():
            if not tank.is_alive:
                continue
            
            for wall in self.walls:
                if tank.get_rect().colliderect(wall.get_rect()):
                    # 简单的碰撞响应 - 后退
                    tank.move_backward()
                    tank.move_backward()
                    break
        
        # 坦克与坦克碰撞
        tank_list = list(self.tanks.values())
        for i, tank1 in enumerate(tank_list):
            if not tank1.is_alive:
                continue
            
            for tank2 in tank_list[i+1:]:
                if not tank2.is_alive:
                    continue
                
                if tank1.get_rect().colliderect(tank2.get_rect()):
                    # 两个坦克都后退
                    tank1.move_backward()
                    tank2.move_backward()
    
    def check_game_over(self):
        """检查游戏是否结束"""
        alive_tanks = [tank for tank in self.tanks.values() if tank.is_alive]
        
        if len(alive_tanks) <= 1:
            self.game_over = True
            if len(alive_tanks) == 1:
                self.winner_id = alive_tanks[0].player_id
    
    def get_game_state(self) -> dict:
        """获取游戏状态（用于网络同步）"""
        tanks_state = {}
        for player_id, tank in self.tanks.items():
            tanks_state[player_id] = tank.get_state()
        
        bullets_state = []
        for bullet in self.bullets:
            bullets_state.append(bullet.get_state())
        
        return {
            "tanks": tanks_state,
            "bullets": bullets_state,
            "game_started": self.game_started,
            "game_over": self.game_over,
            "winner_id": self.winner_id
        }
    
    def apply_game_state(self, state: dict):
        """应用游戏状态（用于客户端同步）"""
        # 更新坦克状态
        tanks_state = state.get("tanks", {})
        for player_id_str, tank_state in tanks_state.items():
            player_id = int(player_id_str) if isinstance(player_id_str, str) else player_id_str
            if player_id not in self.tanks:
                # 如果坦克不存在，创建它
                self.add_tank(player_id)
            self.tanks[player_id].set_state(tank_state)
        
        # 更新子弹状态（简化处理，直接替换）
        bullets_state = state.get("bullets", [])
        self.bullets = []
        for bullet_state in bullets_state:
            bullet = Bullet(
                bullet_state["x"],
                bullet_state["y"],
                bullet_state["angle"],
                bullet_state["owner_id"],
                bullet_state.get("bullet_id")
            )
            self.bullets.append(bullet)
        
        self.game_started = state.get("game_started", False)
        self.game_over = state.get("game_over", False)
        self.winner_id = state.get("winner_id")
    
    def draw(self, screen: pygame.Surface):
        """绘制游戏世界"""
        # 绘制渐变背景
        import math
        for y in range(SCREEN_HEIGHT):
            # 从深绿到更深的绿色渐变
            ratio = y / SCREEN_HEIGHT
            r = int(0 + ratio * 10)
            g = int(100 + ratio * 20)
            b = int(0 + ratio * 10)
            pygame.draw.line(screen, (r, g, b), (0, y), (SCREEN_WIDTH, y))
        
        # 绘制改进的网格背景
        grid_size = 40
        grid_color = (0, 120, 0, 80)  # 半透明绿色
        
        # 创建半透明表面用于网格
        grid_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        
        # 绘制网格线
        for x in range(0, SCREEN_WIDTH, grid_size):
            pygame.draw.line(grid_surface, (0, 120, 0, 60), (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, grid_size):
            pygame.draw.line(grid_surface, (0, 120, 0, 60), (0, y), (SCREEN_WIDTH, y), 1)
        
        # 绘制网格交叉点
        for x in range(0, SCREEN_WIDTH, grid_size):
            for y in range(0, SCREEN_HEIGHT, grid_size):
                pygame.draw.circle(grid_surface, (0, 150, 0, 40), (x, y), 2)
        
        screen.blit(grid_surface, (0, 0))
        
        # 绘制墙壁（带阴影）
        for wall in self.walls:
            wall.draw(screen)
        
        # 绘制坦克阴影
        for tank in self.tanks.values():
            if tank.is_alive:
                shadow_rect = pygame.Rect(
                    int(tank.x) + 3, 
                    int(tank.y) + 3, 
                    tank.size, 
                    tank.size
                )
                shadow_surface = pygame.Surface((tank.size, tank.size), pygame.SRCALPHA)
                pygame.draw.ellipse(shadow_surface, (0, 0, 0, 100), shadow_surface.get_rect())
                screen.blit(shadow_surface, shadow_rect)
        
        # 绘制子弹
        for bullet in self.bullets:
            bullet.draw(screen)
        
        # 绘制坦克
        for tank in self.tanks.values():
            tank.draw(screen)
    
    def start_game(self):
        """开始游戏"""
        self.game_started = True
        self.game_over = False
        self.winner_id = None
        
        # 重置所有坦克
        for tank in self.tanks.values():
            tank.respawn()
    
    def reset_game(self):
        """重置游戏"""
        self.game_started = False
        self.game_over = False
        self.winner_id = None
        self.bullets.clear()
        
        # 重置所有坦克
        for tank in self.tanks.values():
            tank.respawn()

