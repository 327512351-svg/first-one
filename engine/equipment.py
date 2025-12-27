"""
装备系统 - DNF风格
实现装备基础、强化、套装、背包
"""
import random
from typing import Optional, Dict, List
from engine.config import *


class EquipmentType:
    """装备类型枚举"""
    WEAPON = "weapon"      # 武器
    ARMOR = "armor"        # 防具
    ACCESSORY = "accessory"  # 饰品


class Rarity:
    """稀有度枚举"""
    COMMON = "common"        # 普通
    UNCOMMON = "uncommon"    # 高级
    RARE = "rare"            # 稀有
    EPIC = "epic"            # 史诗
    LEGENDARY = "legendary"  # 传说


class Equipment:
    """装备基类"""
    
    def __init__(self, name: str, equipment_type: str, rarity: str, 
                 level: int = 1, strength: int = 0, intelligence: int = 0,
                 vitality: int = 0, spirit: int = 0, attack: int = 0, 
                 defense: int = 0, set_name: str = None):
        """
        初始化装备
        :param name: 装备名称
        :param equipment_type: 装备类型
        :param rarity: 稀有度
        :param level: 装备等级
        :param strength: 力量加成
        :param intelligence: 智力加成
        :param vitality: 体力加成
        :param spirit: 精神加成
        :param attack: 攻击力加成
        :param defense: 防御力加成
        :param set_name: 套装名称
        """
        self.name = name
        self.equipment_type = equipment_type
        self.rarity = rarity
        self.level = level
        self.set_name = set_name
        
        # 属性加成
        self.strength = strength
        self.intelligence = intelligence
        self.vitality = vitality
        self.spirit = spirit
        self.attack = attack
        self.defense = defense
        
        # 强化等级
        self.enhancement_level = 0
        self.max_enhancement = 10
        
        # 计算基础属性（根据稀有度）
        self._calculate_base_stats()
    
    def _calculate_base_stats(self):
        """计算基础属性（根据稀有度）"""
        rarity_multiplier = {
            Rarity.COMMON: 1.0,
            Rarity.UNCOMMON: 1.2,
            Rarity.RARE: 1.5,
            Rarity.EPIC: 2.0,
            Rarity.LEGENDARY: 3.0
        }
        
        multiplier = rarity_multiplier.get(self.rarity, 1.0)
        
        # 应用稀有度倍率
        self.strength = int(self.strength * multiplier)
        self.intelligence = int(self.intelligence * multiplier)
        self.vitality = int(self.vitality * multiplier)
        self.spirit = int(self.spirit * multiplier)
        self.attack = int(self.attack * multiplier)
        self.defense = int(self.defense * multiplier)
        
        # 应用等级倍率
        level_multiplier = 1.0 + (self.level - 1) * 0.1
        self.strength = int(self.strength * level_multiplier)
        self.intelligence = int(self.intelligence * level_multiplier)
        self.vitality = int(self.vitality * level_multiplier)
        self.spirit = int(self.spirit * level_multiplier)
        self.attack = int(self.attack * level_multiplier)
        self.defense = int(self.defense * level_multiplier)
    
    def enhance(self) -> bool:
        """强化装备"""
        if self.enhancement_level >= self.max_enhancement:
            return False
        
        self.enhancement_level += 1
        
        # 强化增加10%属性
        enhancement_bonus = 1.0 + (self.enhancement_level * 0.1)
        self.strength = int(self.strength * enhancement_bonus)
        self.intelligence = int(self.intelligence * enhancement_bonus)
        self.vitality = int(self.vitality * enhancement_bonus)
        self.spirit = int(self.spirit * enhancement_bonus)
        self.attack = int(self.attack * enhancement_bonus)
        self.defense = int(self.defense * enhancement_bonus)
        
        return True
    
    def get_color(self):
        """获取装备颜色（根据稀有度）"""
        return RARITY_COLORS.get(self.rarity, WHITE)
    
    def get_stats_dict(self) -> Dict:
        """获取属性字典"""
        return {
            "strength": self.strength,
            "intelligence": self.intelligence,
            "vitality": self.vitality,
            "spirit": self.spirit,
            "attack": self.attack,
            "defense": self.defense
        }


class EquipmentGenerator:
    """装备生成器"""
    
    @staticmethod
    def generate_equipment(level: int = 1, rarity: str = None) -> Equipment:
        """
        生成随机装备
        :param level: 装备等级
        :param rarity: 指定稀有度（None则随机）
        """
        if rarity is None:
            rand = random.random()
            if rand < 0.5:
                rarity = Rarity.COMMON
            elif rand < 0.75:
                rarity = Rarity.UNCOMMON
            elif rand < 0.9:
                rarity = Rarity.RARE
            elif rand < 0.98:
                rarity = Rarity.EPIC
            else:
                rarity = Rarity.LEGENDARY
        
        # 随机装备类型
        equipment_type = random.choice([
            EquipmentType.WEAPON,
            EquipmentType.ARMOR,
            EquipmentType.ACCESSORY
        ])
        
        # 生成装备名称
        name = EquipmentGenerator._generate_name(equipment_type, rarity)
        
        # 生成属性
        base_stat = 5 + level * 2
        
        if equipment_type == EquipmentType.WEAPON:
            # 武器主要加攻击和力量
            attack = base_stat * 2
            strength = base_stat
            intelligence = base_stat // 2
            vitality = 0
            spirit = 0
            defense = 0
        elif equipment_type == EquipmentType.ARMOR:
            # 防具主要加防御和体力
            attack = 0
            strength = base_stat // 2
            intelligence = base_stat // 2
            vitality = base_stat
            spirit = base_stat // 2
            defense = base_stat * 2
        else:  # ACCESSORY
            # 饰品平衡加成
            attack = base_stat
            strength = base_stat
            intelligence = base_stat
            vitality = base_stat
            spirit = base_stat
            defense = base_stat
        
        return Equipment(
            name=name,
            equipment_type=equipment_type,
            rarity=rarity,
            level=level,
            strength=strength,
            intelligence=intelligence,
            vitality=vitality,
            spirit=spirit,
            attack=attack,
            defense=defense
        )
    
    @staticmethod
    def _generate_name(equipment_type: str, rarity: str) -> str:
        """生成装备名称"""
        type_names = {
            EquipmentType.WEAPON: ["剑", "刀", "斧", "锤", "矛"],
            EquipmentType.ARMOR: ["甲", "衣", "袍", "铠", "护甲"],
            EquipmentType.ACCESSORY: ["戒指", "项链", "手镯", "护符", "徽章"]
        }
        
        rarity_prefixes = {
            Rarity.COMMON: ["普通", "粗糙", "破旧"],
            Rarity.UNCOMMON: ["精良", "优质", "坚固"],
            Rarity.RARE: ["稀有", "珍贵", "卓越"],
            Rarity.EPIC: ["史诗", "传奇", "神话"],
            Rarity.LEGENDARY: ["传说", "不朽", "永恒"]
        }
        
        type_name = random.choice(type_names.get(equipment_type, ["装备"]))
        prefix = random.choice(rarity_prefixes.get(rarity, [""]))
        
        return f"{prefix}{type_name}"


class Inventory:
    """背包类"""
    
    def __init__(self, capacity: int = 30):
        """
        初始化背包
        :param capacity: 容量
        """
        self.capacity = capacity
        self.items: List[Equipment] = []
    
    def add_item(self, item: Equipment) -> bool:
        """添加物品"""
        if len(self.items) >= self.capacity:
            return False
        self.items.append(item)
        return True
    
    def remove_item(self, item: Equipment) -> bool:
        """移除物品"""
        if item in self.items:
            self.items.remove(item)
            return True
        return False
    
    def get_items_by_type(self, equipment_type: str) -> List[Equipment]:
        """按类型获取物品"""
        return [item for item in self.items if item.equipment_type == equipment_type]
    
    def get_items_by_rarity(self, rarity: str) -> List[Equipment]:
        """按稀有度获取物品"""
        return [item for item in self.items if item.rarity == rarity]
    
    def is_full(self) -> bool:
        """检查背包是否已满"""
        return len(self.items) >= self.capacity


class EquipmentManager:
    """装备管理器"""
    
    def __init__(self, player):
        """
        初始化装备管理器
        :param player: 玩家对象
        """
        self.player = player
        self.equipped: Dict[str, Optional[Equipment]] = {
            EquipmentType.WEAPON: None,
            EquipmentType.ARMOR: None,
            EquipmentType.ACCESSORY: None
        }
        self.inventory = Inventory()
        
        # 套装计数
        self.set_counts: Dict[str, int] = {}
    
    def equip(self, equipment: Equipment) -> bool:
        """装备物品"""
        # 卸下当前装备
        old_equipment = self.equipped.get(equipment.equipment_type)
        if old_equipment:
            self.unequip(equipment.equipment_type)
        
        # 装备新装备
        self.equipped[equipment.equipment_type] = equipment
        
        # 从背包移除
        if equipment in self.inventory.items:
            self.inventory.remove_item(equipment)
        
        # 更新玩家属性
        self._update_player_stats()
        
        # 更新套装计数
        if equipment.set_name:
            self.set_counts[equipment.set_name] = self.set_counts.get(equipment.set_name, 0) + 1
        
        return True
    
    def unequip(self, equipment_type: str) -> Optional[Equipment]:
        """卸下装备"""
        equipment = self.equipped.get(equipment_type)
        if equipment:
            self.equipped[equipment_type] = None
            
            # 添加到背包
            if not self.inventory.is_full():
                self.inventory.add_item(equipment)
            
            # 更新套装计数
            if equipment.set_name:
                self.set_counts[equipment.set_name] = max(0, self.set_counts.get(equipment.set_name, 0) - 1)
            
            # 更新玩家属性
            self._update_player_stats()
            
            return equipment
        return None
    
    def _update_player_stats(self):
        """更新玩家属性"""
        # 重置属性加成
        total_strength = 0
        total_intelligence = 0
        total_vitality = 0
        total_spirit = 0
        total_attack = 0
        total_defense = 0
        
        # 计算装备属性
        for equipment in self.equipped.values():
            if equipment:
                stats = equipment.get_stats_dict()
                total_strength += stats["strength"]
                total_intelligence += stats["intelligence"]
                total_vitality += stats["vitality"]
                total_spirit += stats["spirit"]
                total_attack += stats["attack"]
                total_defense += stats["defense"]
        
        # 应用套装效果（2件套、4件套）
        for set_name, count in self.set_counts.items():
            if count >= 2:
                # 2件套效果：全属性+10%
                total_strength = int(total_strength * 1.1)
                total_intelligence = int(total_intelligence * 1.1)
                total_vitality = int(total_vitality * 1.1)
                total_spirit = int(total_spirit * 1.1)
            
            if count >= 4:
                # 4件套效果：攻击和防御+20%
                total_attack = int(total_attack * 1.2)
                total_defense = int(total_defense * 1.2)
        
        # 更新玩家属性
        # 注意：这里需要重新计算，因为装备属性是加成的
        # 实际实现中，应该在Player类中添加装备属性加成字段
        # 这里简化处理，直接修改base_attack和base_defense
        # 实际应该保存原始值和装备加成值
        pass  # 装备属性加成在Player类中处理
    
    def get_equipped(self, equipment_type: str) -> Optional[Equipment]:
        """获取已装备的物品"""
        return self.equipped.get(equipment_type)

