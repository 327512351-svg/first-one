"""
掉落系统 - DNF风格
实现掉落表、掉落物生成、拾取
"""
import random
import math
import pygame  # type: ignore
from typing import List, Optional
from engine.config import *
from engine.equipment import Equipment, EquipmentGenerator, Rarity


class DropType:
    """掉落物类型枚举"""
    EQUIPMENT = "equipment"    # 装备
    CONSUMABLE = "consumable"  # 消耗品
    MATERIAL = "material"      # 材料
    GOLD = "gold"              # 金币


class DropItem:
    """掉落物基类"""
    
    def __init__(self, x: float, y: float, drop_type: str):
        """
        初始化掉落物
        :param x: X坐标
        :param y: Y坐标
        :param drop_type: 掉落物类型
        """
        self.x = float(x)
        self.y = float(y)
        self.drop_type = drop_type
        self.size = 20
        self.pickup_range = 50  # 拾取范围
        self.blink_timer = 0  # 闪烁计时器
        self.collected = False
    
    def update(self):
        """更新掉落物"""
        self.blink_timer += 1
    
    def can_pickup(self, player_x: float, player_y: float) -> bool:
        """检查是否可以拾取"""
        dx = self.x - player_x
        dy = self.y - player_y
        distance = math.sqrt(dx * dx + dy * dy)
        return distance <= self.pickup_range
    
    def get_rect(self) -> pygame.Rect:
        """获取碰撞矩形"""
        return pygame.Rect(
            int(self.x - self.size // 2),
            int(self.y - self.size // 2),
            self.size,
            self.size
        )
    
    def draw(self, screen: pygame.Surface):
        """绘制掉落物"""
        if self.collected:
            return
        
        # 闪烁效果
        if (self.blink_timer // 10) % 2 == 0:
            return
        
        # 子类实现具体绘制


class EquipmentDrop(DropItem):
    """装备掉落物"""
    
    def __init__(self, x: float, y: float, equipment: Equipment):
        super().__init__(x, y, DropType.EQUIPMENT)
        self.equipment = equipment
        self.color = equipment.get_color()
    
    def draw(self, screen: pygame.Surface):
        """绘制装备掉落物"""
        if self.collected:
            return
        
        # 闪烁效果
        if (self.blink_timer // 10) % 2 == 0:
            return
        
        # 绘制装备图标（用矩形表示）
        rect = self.get_rect()
        pygame.draw.rect(screen, self.color, rect)
        pygame.draw.rect(screen, WHITE, rect, 2)
        
        # 绘制稀有度光晕
        if self.equipment.rarity in [Rarity.EPIC, Rarity.LEGENDARY]:
            glow_size = self.size + 4
            glow_rect = pygame.Rect(
                int(self.x - glow_size // 2),
                int(self.y - glow_size // 2),
                glow_size,
                glow_size
            )
            glow_surface = pygame.Surface((glow_size, glow_size), pygame.SRCALPHA)
            glow_color = (*self.color[:3], 100)
            pygame.draw.rect(glow_surface, glow_color, glow_surface.get_rect())
            screen.blit(glow_surface, glow_rect)


class GoldDrop(DropItem):
    """金币掉落物"""
    
    def __init__(self, x: float, y: float, amount: int):
        super().__init__(x, y, DropType.GOLD)
        self.amount = amount
        self.color = YELLOW
    
    def draw(self, screen: pygame.Surface):
        """绘制金币"""
        if self.collected:
            return
        
        # 闪烁效果
        if (self.blink_timer // 10) % 2 == 0:
            return
        
        # 绘制金币（圆形）
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size // 2)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.size // 2, 2)


class ConsumableDrop(DropItem):
    """消耗品掉落物"""
    
    def __init__(self, x: float, y: float, consumable_type: str):
        super().__init__(x, y, DropType.CONSUMABLE)
        self.consumable_type = consumable_type
        
        # 根据类型设置颜色
        colors = {
            "hp_potion": GREEN,
            "mp_potion": BLUE,
            "bomb": RED
        }
        self.color = colors.get(consumable_type, WHITE)
    
    def draw(self, screen: pygame.Surface):
        """绘制消耗品"""
        if self.collected:
            return
        
        if (self.blink_timer // 10) % 2 == 0:
            return
        
        # 绘制消耗品（小矩形）
        rect = self.get_rect()
        pygame.draw.rect(screen, self.color, rect)
        pygame.draw.rect(screen, WHITE, rect, 2)


class MaterialDrop(DropItem):
    """材料掉落物"""
    
    def __init__(self, x: float, y: float, material_type: str):
        super().__init__(x, y, DropType.MATERIAL)
        self.material_type = material_type
        self.color = GRAY
    
    def draw(self, screen: pygame.Surface):
        """绘制材料"""
        if self.collected:
            return
        
        if (self.blink_timer // 10) % 2 == 0:
            return
        
        # 绘制材料（小方块）
        rect = self.get_rect()
        pygame.draw.rect(screen, self.color, rect)
        pygame.draw.rect(screen, WHITE, rect, 1)


class DropSystem:
    """掉落系统"""
    
    def __init__(self):
        """初始化掉落系统"""
        self.drops: List[DropItem] = []
    
    def generate_drops(self, x: float, y: float, enemy_type: str, floor: int):
        """
        生成掉落物
        :param x: 掉落位置X
        :param y: 掉落位置Y
        :param enemy_type: 敌人类型
        :param floor: 层数
        """
        # 金币（必定掉落）
        gold_amount = GOLD_PER_ENEMY
        if enemy_type == "boss":
            gold_amount *= 10
        elif enemy_type == "elite":
            gold_amount *= 3
        
        self.drops.append(GoldDrop(x, y, gold_amount))
        
        # 装备掉落
        if random.random() < DROP_CHANCE_EQUIPMENT:
            equipment_level = floor
            # Boss和精英有更高概率掉落高稀有度装备
            if enemy_type == "boss":
                rarity_roll = random.random()
                if rarity_roll < 0.3:
                    rarity = Rarity.LEGENDARY
                elif rarity_roll < 0.6:
                    rarity = Rarity.EPIC
                else:
                    rarity = Rarity.RARE
            elif enemy_type == "elite":
                rarity_roll = random.random()
                if rarity_roll < 0.2:
                    rarity = Rarity.EPIC
                elif rarity_roll < 0.5:
                    rarity = Rarity.RARE
                else:
                    rarity = Rarity.UNCOMMON
            else:
                rarity = None  # 随机
            
            equipment = EquipmentGenerator.generate_equipment(equipment_level, rarity)
            # 随机位置偏移
            offset_x = random.uniform(-30, 30)
            offset_y = random.uniform(-30, 30)
            self.drops.append(EquipmentDrop(x + offset_x, y + offset_y, equipment))
        
        # 消耗品掉落
        if random.random() < DROP_CHANCE_CONSUMABLE:
            consumable_type = random.choice(["hp_potion", "mp_potion", "bomb"])
            offset_x = random.uniform(-30, 30)
            offset_y = random.uniform(-30, 30)
            self.drops.append(ConsumableDrop(x + offset_x, y + offset_y, consumable_type))
        
        # 材料掉落
        if random.random() < DROP_CHANCE_MATERIAL:
            material_type = random.choice(["iron", "crystal", "essence"])
            offset_x = random.uniform(-30, 30)
            offset_y = random.uniform(-30, 30)
            self.drops.append(MaterialDrop(x + offset_x, y + offset_y, material_type))
    
    def update(self, player_x: float, player_y: float, player=None, equipment_manager=None):
        """更新掉落物"""
        for drop in self.drops[:]:
            drop.update()
            
            # 检查拾取
            if drop.can_pickup(player_x, player_y) and not drop.collected:
                self._pickup_item(drop, player, equipment_manager)
                drop.collected = True
                self.drops.remove(drop)
    
    def _pickup_item(self, drop: DropItem, player, equipment_manager=None):
        """拾取物品"""
        if drop.drop_type == DropType.EQUIPMENT and isinstance(drop, EquipmentDrop):
            # 装备拾取
            if equipment_manager:
                if not equipment_manager.inventory.is_full():
                    equipment_manager.inventory.add_item(drop.equipment)
        elif drop.drop_type == DropType.GOLD and isinstance(drop, GoldDrop):
            # 金币拾取
            if player:
                player.add_gold(drop.amount)
        elif drop.drop_type == DropType.CONSUMABLE and isinstance(drop, ConsumableDrop):
            # 消耗品拾取
            if player:
                if drop.consumable_type == "hp_potion":
                    player.health = min(player.max_health, player.health + 50)
                elif drop.consumable_type == "mp_potion":
                    player.mp = min(player.max_mp, player.mp + 30)
                elif drop.consumable_type == "bomb":
                    # 炸弹效果（清屏）由游戏世界处理
                    pass
    
    def draw(self, screen: pygame.Surface):
        """绘制所有掉落物"""
        for drop in self.drops:
            drop.draw(screen)
    
    def clear(self):
        """清空所有掉落物"""
        self.drops.clear()

