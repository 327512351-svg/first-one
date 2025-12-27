"""
玩家角色类 - DNF风格
扩展Fighter类，添加MP系统、属性系统、等级系统
"""
import pygame  # type: ignore
from typing import Optional
from engine.fighter import Fighter, FighterState
from engine.config import *


class Player(Fighter):
    """玩家角色类 - DNF风格"""
    
    def __init__(self, x: float, y: float, class_name: str = "swordsman"):
        """
        初始化玩家角色
        :param x: X坐标
        :param y: Y坐标
        :param class_name: 职业名称
        """
        super().__init__(x, y, 0)  # 玩家ID固定为0
        
        # 职业信息
        self.class_name = class_name
        self.class_data = CLASSES.get(class_name, CLASSES["swordsman"])
        self.attack_type = self.class_data["attack_type"]
        self.color = self.class_data["color"]
        
        # 属性系统（DNF风格）
        self.strength = self.class_data["base_str"]  # 力量
        self.intelligence = self.class_data["base_int"]  # 智力
        self.vitality = self.class_data["base_vit"]  # 体力
        self.spirit = self.class_data["base_spr"]  # 精神
        
        # 计算基础属性
        self.base_attack = self.strength * STRENGTH_TO_ATTACK
        self.base_magic_attack = self.intelligence * INTELLIGENCE_TO_MAGIC
        self.base_defense = self.vitality * 0.5
        
        # MP系统（替代能量系统）
        self.mp = PLAYER_MAX_MP
        self.max_mp = PLAYER_MAX_MP
        self.mp_recover_rate = MP_RECOVER_RATE
        
        # 等级系统
        self.level = 1
        self.exp = 0
        self.exp_to_next = BASE_EXP_REQUIRED
        self.stat_points = 0  # 未分配的属性点
        self.skill_points = 0  # 未分配的技能点
        
        # 金币
        self.gold = 0
        
        # 更新生命值上限（基于体力）
        self.max_health = self.vitality * VITALITY_TO_HP
        self.health = self.max_health
        
        # 更新MP上限（基于精神）
        self.max_mp = self.spirit * SPIRIT_TO_MP
        self.mp = self.max_mp
        
        # 初始化属性
        self._update_attributes()

        # ========== 动画（仅用于 swordsman 测试） ==========
        self.animator = None
        self.pending_attack: Optional[dict] = None
        if self.class_name == "swordsman":
            try:
                import os
                from engine.animation import Animator
                from engine.config import FPS, FIGHTER_WIDTH, FIGHTER_HEIGHT, FIGHTER_RENDER_SCALE

                folder = os.path.join(
                    os.path.abspath(os.path.join(os.path.dirname(__file__), "..")),
                    "assets",
                    "images",
                    "characters",
                    "swordsman",
                )
                render_w = int(FIGHTER_WIDTH * max(1, int(FIGHTER_RENDER_SCALE)))
                render_h = int(FIGHTER_HEIGHT * max(1, int(FIGHTER_RENDER_SCALE)))
                anim = Animator(folder, (render_w, render_h), game_fps=FPS)
                # 只有目录里确实有 idle 帧才启用动画
                if anim.has_clip("idle"):
                    self.animator = anim
            except Exception:
                self.animator = None
    
    def add_exp(self, amount: int):
        """获得经验值"""
        self.exp += amount
        
        # 检查升级
        while self.exp >= self.exp_to_next:
            self.level_up()
    
    def level_up(self):
        """升级"""
        self.exp -= self.exp_to_next
        self.level += 1
        
        # 计算下一级所需经验
        self.exp_to_next = int(BASE_EXP_REQUIRED * (EXP_GROWTH_RATE ** (self.level - 1)))
        
        # 获得属性点和技能点
        self.stat_points += STAT_POINTS_PER_LEVEL
        self.skill_points += SKILL_POINTS_PER_LEVEL
        
        # 属性自然增长
        self.strength += 1
        self.intelligence += 1
        self.vitality += 1
        self.spirit += 1
        
        # 更新属性
        self._update_attributes()
        
        # 恢复HP和MP
        self.health = self.max_health
        self.mp = self.max_mp
    
    def add_stat_point(self, stat: str):
        """分配属性点"""
        if self.stat_points <= 0:
            return False
        
        if stat == "strength":
            self.strength += 1
        elif stat == "intelligence":
            self.intelligence += 1
        elif stat == "vitality":
            self.vitality += 1
        elif stat == "spirit":
            self.spirit += 1
        else:
            return False
        
        self.stat_points -= 1
        self._update_attributes()
        return True
    
    def _update_attributes(self):
        """更新属性（基于基础属性）"""
        # 更新攻击力
        self.base_attack = self.strength * STRENGTH_TO_ATTACK
        self.base_magic_attack = self.intelligence * INTELLIGENCE_TO_MAGIC
        self.base_defense = self.vitality * 0.5
        
        # 更新HP上限
        old_max_health = self.max_health
        self.max_health = self.vitality * VITALITY_TO_HP
        # 保持当前HP比例
        if old_max_health > 0:
            health_ratio = self.health / old_max_health
            self.health = int(self.max_health * health_ratio)
        
        # 更新MP上限
        old_max_mp = self.max_mp
        self.max_mp = self.spirit * SPIRIT_TO_MP
        # 保持当前MP比例
        if old_max_mp > 0:
            mp_ratio = self.mp / old_max_mp
            self.mp = int(self.max_mp * mp_ratio)
        
        # 更新MP恢复速度（精神影响）
        self.mp_recover_rate = MP_RECOVER_RATE + (self.spirit * 0.01)
    
    def consume_mp(self, amount: int) -> bool:
        """消耗MP"""
        if self.mp >= amount:
            self.mp -= amount
            return True
        return False
    
    def recover_mp(self, amount: float):
        """恢复MP"""
        self.mp = min(self.max_mp, self.mp + amount)
    
    def add_gold(self, amount: int):
        """获得金币"""
        self.gold += amount
    
    def spend_gold(self, amount: int) -> bool:
        """花费金币"""
        if self.gold >= amount:
            self.gold -= amount
            return True
        return False
    
    def get_attack_damage(self) -> int:
        """获取当前攻击的伤害值（考虑属性）"""
        base_damage = super().get_attack_damage()
        
        if self.current_attack == "light":
            return int(base_damage + self.base_attack * 0.5)
        elif self.current_attack == "heavy":
            return int(base_damage + self.base_attack)
        elif self.current_attack == "skill1":
            if self.attack_type == "magic":
                return int(base_damage + self.base_magic_attack)
            else:
                return int(base_damage + self.base_attack)
        elif self.current_attack == "skill2":
            if self.attack_type == "magic":
                return int(base_damage + self.base_magic_attack * 1.5)
            else:
                return int(base_damage + self.base_attack * 1.5)
        
        return base_damage
    
    def update(self):
        """更新玩家状态"""
        super().update()
        
        # MP自动恢复
        if self.mp < self.max_mp:
            self.recover_mp(self.mp_recover_rate)
        
        # 确保MP不超过上限
        self.mp = min(self.max_mp, self.mp)
    
    def skill1(self, mp_cost: int = None):
        """技能1（使用MP）"""
        if mp_cost is None:
            mp_cost = SKILL_BASE_MP_COST
        
        if not self.consume_mp(mp_cost):
            return False
        
        # 调用父类的skill1方法
        return super().skill1()
    
    def skill2(self, mp_cost: int = None):
        """技能2（使用MP）"""
        if mp_cost is None:
            mp_cost = SKILL_BASE_MP_COST * 2
        
        if not self.consume_mp(mp_cost):
            return False
        
        # 调用父类的skill2方法
        return super().skill2()
    
    def get_state_dict(self) -> dict:
        """获取玩家状态字典（用于保存）"""
        return {
            "class_name": self.class_name,
            "level": self.level,
            "exp": self.exp,
            "exp_to_next": self.exp_to_next,
            "strength": self.strength,
            "intelligence": self.intelligence,
            "vitality": self.vitality,
            "spirit": self.spirit,
            "stat_points": self.stat_points,
            "skill_points": self.skill_points,
            "gold": self.gold,
            "health": self.health,
            "max_health": self.max_health,
            "mp": self.mp,
            "max_mp": self.max_mp
        }

