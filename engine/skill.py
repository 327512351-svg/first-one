"""
技能系统 - DNF风格
实现技能基类、技能树、职业技能
"""
from typing import Dict, List, Optional
from engine.config import *


class SkillType:
    """技能类型枚举"""
    NORMAL_ATTACK = "normal_attack"  # 普通攻击
    ACTIVE_SKILL = "active_skill"    # 主动技能
    ULTIMATE = "ultimate"           # 大招
    PASSIVE = "passive"              # 被动技能


class Skill:
    """技能基类"""
    
    def __init__(self, name: str, description: str, skill_type: str, 
                 mp_cost: int = 0, cooldown: int = 0, damage: int = 0,
                 level: int = 1, max_level: int = SKILL_LEVEL_MAX):
        """
        初始化技能
        :param name: 技能名称
        :param description: 技能描述
        :param skill_type: 技能类型
        :param mp_cost: MP消耗
        :param cooldown: 冷却时间（帧数）
        :param damage: 基础伤害
        :param level: 当前等级
        :param max_level: 最大等级
        """
        self.name = name
        self.description = description
        self.skill_type = skill_type
        self.mp_cost = mp_cost
        self.base_cooldown = cooldown
        self.base_damage = damage
        self.level = level
        self.max_level = max_level
        
        self.cooldown_timer = 0
        self.unlocked = False
    
    def get_mp_cost(self) -> int:
        """获取当前MP消耗"""
        return self.mp_cost
    
    def get_cooldown(self) -> int:
        """获取当前冷却时间"""
        cooldown_reduction = self.level * SKILL_COOLDOWN_REDUCTION_PER_LEVEL
        return max(1, int(self.base_cooldown * (1 - cooldown_reduction)))
    
    def get_damage(self) -> int:
        """获取当前伤害"""
        damage_bonus = 1.0 + (self.level - 1) * SKILL_DAMAGE_PER_LEVEL
        return int(self.base_damage * damage_bonus)
    
    def can_use(self, current_mp: int) -> bool:
        """检查是否可以使用"""
        if not self.unlocked:
            return False
        if self.cooldown_timer > 0:
            return False
        if current_mp < self.get_mp_cost():
            return False
        return True
    
    def use(self):
        """使用技能"""
        self.cooldown_timer = self.get_cooldown()
    
    def update(self):
        """更新技能状态"""
        if self.cooldown_timer > 0:
            self.cooldown_timer -= 1
    
    def level_up(self) -> bool:
        """升级技能"""
        if self.level < self.max_level:
            self.level += 1
            return True
        return False
    
    def unlock(self):
        """解锁技能"""
        self.unlocked = True


class SkillTree:
    """技能树类"""
    
    def __init__(self, class_name: str):
        """
        初始化技能树
        :param class_name: 职业名称
        """
        self.class_name = class_name
        self.skills: Dict[str, Skill] = {}
        self.skill_points = 0
        
        # 初始化职业技能
        self._init_class_skills()
    
    def _init_class_skills(self):
        """初始化职业技能"""
        if self.class_name == "swordsman":
            self._init_swordsman_skills()
        elif self.class_name == "mage":
            self._init_mage_skills()
        elif self.class_name == "fighter":
            self._init_fighter_skills()
        elif self.class_name == "gunner":
            self._init_gunner_skills()
    
    def _init_swordsman_skills(self):
        """初始化剑士技能"""
        # 基础技能
        self.skills["light_attack"] = Skill(
            "轻攻击", "快速挥砍", SkillType.NORMAL_ATTACK,
            mp_cost=0, cooldown=LIGHT_ATTACK_COOLDOWN, damage=LIGHT_ATTACK_DAMAGE
        )
        self.skills["light_attack"].unlock()
        
        self.skills["heavy_attack"] = Skill(
            "重攻击", "强力挥砍", SkillType.NORMAL_ATTACK,
            mp_cost=0, cooldown=HEAVY_ATTACK_COOLDOWN, damage=HEAVY_ATTACK_DAMAGE
        )
        self.skills["heavy_attack"].unlock()
        
        # 主动技能
        self.skills["triple_slash"] = Skill(
            "三段斩", "向前快速三段斩击", SkillType.ACTIVE_SKILL,
            mp_cost=20, cooldown=60, damage=40, level=1
        )
        
        self.skills["draw_sword"] = Skill(
            "拔刀斩", "快速拔刀造成大量伤害", SkillType.ACTIVE_SKILL,
            mp_cost=30, cooldown=90, damage=60, level=1
        )
        
        self.skills["rising_dragon"] = Skill(
            "破军升龙击", "向上挑击，可浮空敌人", SkillType.ACTIVE_SKILL,
            mp_cost=25, cooldown=75, damage=50, level=1
        )
        
        # 大招
        self.skills["phantom_sword"] = Skill(
            "幻影剑舞", "连续快速斩击，造成大量伤害", SkillType.ULTIMATE,
            mp_cost=50, cooldown=180, damage=150, level=1
        )
    
    def _init_mage_skills(self):
        """初始化法师技能"""
        # 基础技能
        self.skills["magic_missile"] = Skill(
            "魔法弹", "发射魔法弹", SkillType.NORMAL_ATTACK,
            mp_cost=0, cooldown=LIGHT_ATTACK_COOLDOWN, damage=LIGHT_ATTACK_DAMAGE
        )
        self.skills["magic_missile"].unlock()
        
        self.skills["fireball"] = Skill(
            "火球", "发射火球", SkillType.NORMAL_ATTACK,
            mp_cost=5, cooldown=HEAVY_ATTACK_COOLDOWN, damage=HEAVY_ATTACK_DAMAGE
        )
        self.skills["fireball"].unlock()
        
        # 主动技能
        self.skills["fire_wall"] = Skill(
            "火墙", "在地面创造火墙", SkillType.ACTIVE_SKILL,
            mp_cost=25, cooldown=90, damage=30, level=1
        )
        
        self.skills["ice_wall"] = Skill(
            "冰墙", "在地面创造冰墙，减速敌人", SkillType.ACTIVE_SKILL,
            mp_cost=25, cooldown=90, damage=25, level=1
        )
        
        self.skills["lightning"] = Skill(
            "雷击", "从天而降的雷电", SkillType.ACTIVE_SKILL,
            mp_cost=30, cooldown=100, damage=50, level=1
        )
        
        # 大招
        self.skills["meteor"] = Skill(
            "陨石术", "召唤陨石造成巨大伤害", SkillType.ULTIMATE,
            mp_cost=60, cooldown=200, damage=200, level=1
        )
    
    def _init_fighter_skills(self):
        """初始化格斗家技能"""
        # 基础技能
        self.skills["punch"] = Skill(
            "拳", "快速出拳", SkillType.NORMAL_ATTACK,
            mp_cost=0, cooldown=LIGHT_ATTACK_COOLDOWN, damage=LIGHT_ATTACK_DAMAGE
        )
        self.skills["punch"].unlock()
        
        self.skills["kick"] = Skill(
            "脚", "强力踢击", SkillType.NORMAL_ATTACK,
            mp_cost=0, cooldown=HEAVY_ATTACK_COOLDOWN, damage=HEAVY_ATTACK_DAMAGE
        )
        self.skills["kick"].unlock()
        
        # 主动技能
        self.skills["tornado_kick"] = Skill(
            "旋风腿", "旋转踢击周围敌人", SkillType.ACTIVE_SKILL,
            mp_cost=20, cooldown=70, damage=35, level=1
        )
        
        self.skills["rising_punch"] = Skill(
            "升龙拳", "向上出拳，可浮空敌人", SkillType.ACTIVE_SKILL,
            mp_cost=25, cooldown=80, damage=45, level=1
        )
        
        self.skills["crushing_punch"] = Skill(
            "崩拳", "强力拳击，可击退敌人", SkillType.ACTIVE_SKILL,
            mp_cost=22, cooldown=75, damage=40, level=1
        )
        
        # 大招
        self.skills["awakening"] = Skill(
            "觉醒技", "爆发全部力量", SkillType.ULTIMATE,
            mp_cost=50, cooldown=180, damage=150, level=1
        )
    
    def _init_gunner_skills(self):
        """初始化枪手技能"""
        # 基础技能
        self.skills["shoot"] = Skill(
            "射击", "快速射击", SkillType.NORMAL_ATTACK,
            mp_cost=0, cooldown=LIGHT_ATTACK_COOLDOWN, damage=LIGHT_ATTACK_DAMAGE
        )
        self.skills["shoot"].unlock()
        
        self.skills["grenade"] = Skill(
            "手雷", "投掷手雷", SkillType.NORMAL_ATTACK,
            mp_cost=5, cooldown=HEAVY_ATTACK_COOLDOWN, damage=HEAVY_ATTACK_DAMAGE
        )
        self.skills["grenade"].unlock()
        
        # 主动技能
        self.skills["machine_gun"] = Skill(
            "格林机枪", "连续射击", SkillType.ACTIVE_SKILL,
            mp_cost=20, cooldown=80, damage=30, level=1
        )
        
        self.skills["laser_cannon"] = Skill(
            "激光炮", "发射激光", SkillType.ACTIVE_SKILL,
            mp_cost=30, cooldown=100, damage=60, level=1
        )
        
        self.skills["bbq"] = Skill(
            "BBQ", "将敌人击飞并射击", SkillType.ACTIVE_SKILL,
            mp_cost=25, cooldown=90, damage=50, level=1
        )
        
        # 大招
        self.skills["satellite_ray"] = Skill(
            "卫星射线", "召唤卫星射线", SkillType.ULTIMATE,
            mp_cost=55, cooldown=200, damage=180, level=1
        )
    
    def add_skill_points(self, amount: int):
        """添加技能点"""
        self.skill_points += amount
    
    def unlock_skill(self, skill_name: str) -> bool:
        """解锁技能"""
        if self.skill_points <= 0:
            return False
        
        skill = self.skills.get(skill_name)
        if skill and not skill.unlocked:
            skill.unlock()
            self.skill_points -= 1
            return True
        return False
    
    def upgrade_skill(self, skill_name: str) -> bool:
        """升级技能"""
        if self.skill_points <= 0:
            return False
        
        skill = self.skills.get(skill_name)
        if skill and skill.unlocked:
            if skill.level_up():
                self.skill_points -= 1
                return True
        return False
    
    def get_skill(self, skill_name: str) -> Optional[Skill]:
        """获取技能"""
        return self.skills.get(skill_name)
    
    def update_all_skills(self):
        """更新所有技能状态"""
        for skill in self.skills.values():
            skill.update()

