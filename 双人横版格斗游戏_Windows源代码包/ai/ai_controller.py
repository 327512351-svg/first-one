"""
AI控制器 - 控制AI坦克
"""
import random
import math
from typing import List, Optional
from engine.tank import Tank
from engine.bullet import Bullet


class AIController:
    """AI控制器类"""
    
    def __init__(self, tank: Tank, target_tanks: List[Tank], walls: List):
        """
        初始化AI控制器
        :param tank: 控制的坦克
        :param target_tanks: 目标坦克列表
        :param walls: 墙壁列表
        """
        self.tank = tank
        self.target_tanks = target_tanks
        self.walls = walls
        
        self.move_timer = 0
        self.rotate_timer = 0
        self.shoot_timer = 0
        self.state = 'patrol'  # 'patrol', 'chase', 'attack'
        self.target = None
    
    def update(self) -> Optional[Bullet]:
        """
        更新AI行为
        :return: 如果射击则返回子弹，否则返回None
        """
        if not self.tank.is_alive:
            return None
        
        # 寻找最近的目标
        self.target = self._find_nearest_target()
        
        if self.target:
            distance = self._distance_to_target()
            if distance < 300:
                self.state = 'chase'
            else:
                self.state = 'patrol'
        else:
            self.state = 'patrol'
        
        # 执行行为
        bullet = None
        
        if self.state == 'chase' and self.target:
            # 追击模式
            bullet = self._chase_behavior()
        else:
            # 巡逻模式
            self._patrol_behavior()
        
        return bullet
    
    def _find_nearest_target(self) -> Optional[Tank]:
        """寻找最近的目标"""
        if not self.target_tanks:
            return None
        
        nearest = None
        min_distance = float('inf')
        
        for target in self.target_tanks:
            if not target.is_alive or target.player_id == self.tank.player_id:
                continue
            
            distance = math.sqrt(
                (target.x - self.tank.x) ** 2 + 
                (target.y - self.tank.y) ** 2
            )
            
            if distance < min_distance:
                min_distance = distance
                nearest = target
        
        return nearest
    
    def _distance_to_target(self) -> float:
        """计算到目标的距离"""
        if not self.target:
            return float('inf')
        
        return math.sqrt(
            (self.target.x - self.tank.x) ** 2 + 
            (self.target.y - self.tank.y) ** 2
        )
    
    def _chase_behavior(self) -> Optional[Bullet]:
        """追击行为"""
        if not self.target:
            return None
        
        # 计算到目标的角度
        dx = self.target.x - self.tank.x
        dy = self.target.y - self.tank.y
        target_angle = math.degrees(math.atan2(dx, -dy))
        
        # 角度差
        angle_diff = (target_angle - self.tank.angle + 180) % 360 - 180
        
        # 旋转朝向目标
        if abs(angle_diff) > 5:
            if angle_diff > 0:
                self.tank.rotate_right(4)
            else:
                self.tank.rotate_left(4)
        
        # 移动
        self.move_timer += 1
        if self.move_timer > 30:
            self.move_timer = 0
            if random.random() < 0.7:  # 70%概率前进
                self.tank.move_forward()
        
        # 射击
        self.shoot_timer += 1
        if self.shoot_timer > 60 and abs(angle_diff) < 20:
            self.shoot_timer = 0
            return self.tank.shoot()
        
        return None
    
    def _patrol_behavior(self):
        """巡逻行为"""
        # 随机移动
        self.move_timer += 1
        if self.move_timer > 60:
            self.move_timer = 0
            if random.random() < 0.5:
                self.tank.move_forward()
        
        # 随机旋转
        self.rotate_timer += 1
        if self.rotate_timer > 30:
            self.rotate_timer = 0
            if random.random() < 0.5:
                self.tank.rotate_left(3)
            else:
                self.tank.rotate_right(3)

