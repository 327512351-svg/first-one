"""
连招系统 - DNF风格
实现连招检测、连击计数、连击奖励
"""
from typing import List, Optional
from engine.config import *


class ComboSystem:
    """连招系统类"""
    
    def __init__(self):
        """初始化连招系统"""
        self.combo_count = 0  # 当前连击数
        self.combo_timer = 0  # 连击计时器
        self.last_hit_time = 0  # 上次命中时间
        self.combo_history: List[str] = []  # 连招历史（按键序列）
        self.max_combo = 0  # 最大连击数
        
        # 连招表（定义连招组合）
        self.combo_table = {
            "swordsman": [
                ["light", "light", "heavy"],  # 轻→轻→重
                ["light", "heavy", "up"],     # 轻→重→上挑
                ["heavy", "up", "light"],      # 重→上挑→轻
            ],
            "mage": [
                ["light", "light", "light"],  # 魔法弹×3
                ["light", "heavy", "skill1"], # 魔法弹→火球→技能
            ],
            "fighter": [
                ["light", "light", "light"],  # 拳×3
                ["light", "heavy", "up"],     # 拳→脚→膝撞
            ],
            "gunner": [
                ["light", "light", "heavy"],  # 射击×2→手雷
                ["light", "heavy", "skill1"],  # 射击→手雷→技能
            ]
        }
    
    def reset(self):
        """重置连击"""
        self.combo_count = 0
        self.combo_timer = 0
        self.combo_history.clear()
    
    def add_hit(self, attack_type: str, current_time: int):
        """
        添加一次命中
        :param attack_type: 攻击类型（light, heavy, up, skill1, skill2）
        :param current_time: 当前时间（帧数）
        """
        # 检查连击是否超时
        if current_time - self.last_hit_time > COMBO_TIMEOUT:
            self.reset()
        
        # 添加命中
        self.combo_count += 1
        self.combo_timer = COMBO_TIMEOUT
        self.last_hit_time = current_time
        
        # 记录连招历史
        self.combo_history.append(attack_type)
        if len(self.combo_history) > 10:  # 只保留最近10次
            self.combo_history.pop(0)
        
        # 更新最大连击数
        if self.combo_count > self.max_combo:
            self.max_combo = self.combo_count
    
    def update(self, current_time: int):
        """更新连击计时器"""
        if self.combo_count > 0:
            self.combo_timer -= 1
            if self.combo_timer <= 0:
                self.reset()
    
    def get_damage_multiplier(self) -> float:
        """获取连击伤害倍率"""
        if self.combo_count <= 1:
            return 1.0
        
        multiplier = 1.0 + (self.combo_count - 1) * COMBO_DAMAGE_BONUS_PER_HIT
        return min(multiplier, MAX_COMBO_DAMAGE_BONUS)
    
    def get_mp_recover(self) -> float:
        """获取连击MP恢复量"""
        if self.combo_count <= 1:
            return 0.0
        return COMBO_MP_RECOVER * (self.combo_count - 1)
    
    def check_combo(self, class_name: str) -> Optional[str]:
        """
        检查是否触发连招
        :param class_name: 职业名称
        :return: 连招名称（如果触发），否则None
        """
        if len(self.combo_history) < 3:
            return None
        
        # 获取该职业的连招表
        combos = self.combo_table.get(class_name, [])
        
        # 检查最近3-5次攻击是否匹配连招表
        for combo_pattern in combos:
            if len(self.combo_history) >= len(combo_pattern):
                recent_attacks = self.combo_history[-len(combo_pattern):]
                if recent_attacks == combo_pattern:
                    return f"{class_name}_{combo_pattern}"
        
        return None
    
    def is_active(self) -> bool:
        """检查连击是否激活"""
        return self.combo_count > 0
    
    def get_combo_count(self) -> int:
        """获取当前连击数"""
        return self.combo_count
    
    def get_max_combo(self) -> int:
        """获取最大连击数"""
        return self.max_combo

