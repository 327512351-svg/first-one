"""
房间/副本系统 - DNF风格
实现房间类、副本类、房间类型
"""
import random
from typing import List, Optional
from engine.config import *


class RoomType:
    """房间类型枚举"""
    NORMAL = "normal"      # 普通房间
    ELITE = "elite"        # 精英房间
    BOSS = "boss"          # Boss房间
    SHOP = "shop"          # 商店房间
    TREASURE = "treasure"  # 宝箱房间
    REST = "rest"          # 休息房间


class Room:
    """房间类"""
    
    def __init__(self, room_type: str, floor: int = 1):
        """
        初始化房间
        :param room_type: 房间类型
        :param floor: 所在层数
        """
        self.room_type = room_type
        self.floor = floor
        self.width = ROOM_WIDTH
        self.height = ROOM_HEIGHT
        
        # 敌人列表（将在游戏世界中添加）
        self.enemies: List = []
        
        # 房间状态
        self.cleared = False
        self.entered = False
        self.door_open = False
        
        # 根据房间类型设置
        if room_type == RoomType.SHOP:
            self.has_shop = True
        else:
            self.has_shop = False
        
        if room_type == RoomType.TREASURE:
            self.has_treasure = True
        else:
            self.has_treasure = False
        
        if room_type == RoomType.REST:
            self.can_rest = True
        else:
            self.can_rest = False
    
    def add_enemy(self, enemy):
        """添加敌人"""
        self.enemies.append(enemy)
    
    def remove_enemy(self, enemy):
        """移除敌人"""
        if enemy in self.enemies:
            self.enemies.remove(enemy)
    
    def is_cleared(self) -> bool:
        """检查房间是否已清空"""
        if self.cleared:
            return True
        
        # 商店、宝箱、休息房间不需要清空敌人
        if self.room_type in [RoomType.SHOP, RoomType.TREASURE, RoomType.REST]:
            self.cleared = True
            self.door_open = True
            return True
        
        # 检查是否还有活着的敌人
        alive_enemies = [e for e in self.enemies if hasattr(e, 'health') and e.health > 0]
        if len(alive_enemies) == 0:
            self.cleared = True
            self.door_open = True
            return True
        
        return False
    
    def enter(self):
        """进入房间"""
        self.entered = True
    
    def get_enemy_count(self) -> int:
        """获取敌人数量"""
        return len([e for e in self.enemies if hasattr(e, 'health') and e.health > 0])


class Dungeon:
    """副本类（多个房间组成）"""
    
    def __init__(self, floor: int = 1):
        """
        初始化副本
        :param floor: 层数
        """
        self.floor = floor
        self.rooms: List[Room] = []
        self.current_room_index = 0
        
        # 生成房间
        self._generate_rooms()
    
    def _generate_rooms(self):
        """生成房间"""
        room_count = ROOMS_PER_FLOOR
        
        for i in range(room_count):
            # 确定房间类型
            if i == 0:
                # 第一个房间总是普通房间
                room_type = RoomType.NORMAL
            elif i == room_count - 1:
                # 最后一个房间是Boss房间
                room_type = RoomType.BOSS
            elif (i + 1) % BOSS_ROOM_INTERVAL == 0:
                # 每N个房间一个Boss
                room_type = RoomType.BOSS
            else:
                # 随机生成其他类型房间
                rand = random.random()
                if rand < ELITE_ROOM_CHANCE:
                    room_type = RoomType.ELITE
                elif rand < ELITE_ROOM_CHANCE + SHOP_ROOM_CHANCE:
                    room_type = RoomType.SHOP
                elif rand < ELITE_ROOM_CHANCE + SHOP_ROOM_CHANCE + TREASURE_ROOM_CHANCE:
                    room_type = RoomType.TREASURE
                elif rand < ELITE_ROOM_CHANCE + SHOP_ROOM_CHANCE + TREASURE_ROOM_CHANCE + REST_ROOM_CHANCE:
                    room_type = RoomType.REST
                else:
                    room_type = RoomType.NORMAL
            
            room = Room(room_type, self.floor)
            self.rooms.append(room)
    
    def get_current_room(self) -> Optional[Room]:
        """获取当前房间"""
        if 0 <= self.current_room_index < len(self.rooms):
            return self.rooms[self.current_room_index]
        return None
    
    def next_room(self) -> bool:
        """进入下一个房间"""
        if self.current_room_index < len(self.rooms) - 1:
            self.current_room_index += 1
            room = self.get_current_room()
            if room:
                room.enter()
            return True
        return False
    
    def is_completed(self) -> bool:
        """检查副本是否完成"""
        return self.current_room_index >= len(self.rooms) - 1 and \
               self.get_current_room() and \
               self.get_current_room().is_cleared()
    
    def get_progress(self) -> tuple:
        """获取进度（当前房间/总房间数）"""
        return (self.current_room_index + 1, len(self.rooms))

