"""
攻击效果类
处理攻击判定、伤害计算和视觉效果
"""
import pygame  # type: ignore
from engine.config import *


class Attack:
    """攻击效果类"""
    
    def __init__(self, owner_id: int, attack_type: str, x: float, y: float, facing: int, damage: int):
        """
        初始化攻击
        :param owner_id: 攻击者玩家ID
        :param attack_type: 攻击类型（light, heavy, skill1, skill2）
        :param x: 攻击起始X坐标
        :param y: 攻击起始Y坐标
        :param facing: 攻击方向（1=右，-1=左）
        :param damage: 伤害值
        """
        self.owner_id = owner_id
        self.attack_type = attack_type
        self.x = x
        self.y = y
        self.facing = facing
        self.damage = damage
        
        # 攻击持续时间
        if attack_type == "light":
            self.duration = LIGHT_ATTACK_COOLDOWN // 2
        elif attack_type == "heavy":
            self.duration = HEAVY_ATTACK_COOLDOWN // 2
        elif attack_type == "skill1":
            self.duration = SKILL1_COOLDOWN // 2
        elif attack_type == "skill2":
            self.duration = SKILL2_COOLDOWN // 2
        else:
            self.duration = 10
        
        self.timer = self.duration
        
        # 攻击范围
        self.range = ATTACK_RANGE
        
        # 已命中的目标（避免重复伤害）
        self.hit_targets = set()
        
        # 击退力度
        if attack_type == "heavy" or attack_type == "skill2":
            self.knockback = 5
        elif attack_type == "skill1":
            self.knockback = 3
        else:
            self.knockback = 1
    
    def get_rect(self) -> pygame.Rect:
        """获取攻击判定矩形"""
        if self.facing > 0:  # 面向右
            return pygame.Rect(
                int(self.x),
                int(self.y - FIGHTER_HEIGHT // 2),
                int(self.range),
                FIGHTER_HEIGHT
            )
        else:  # 面向左
            return pygame.Rect(
                int(self.x - self.range),
                int(self.y - FIGHTER_HEIGHT // 2),
                int(self.range),
                FIGHTER_HEIGHT
            )
    
    def check_hit(self, fighter_id: int) -> bool:
        """检查是否已命中该目标"""
        return fighter_id in self.hit_targets
    
    def mark_hit(self, fighter_id: int):
        """标记已命中目标"""
        self.hit_targets.add(fighter_id)
    
    def update(self):
        """更新攻击状态"""
        self.timer -= 1
    
    def is_active(self) -> bool:
        """检查攻击是否仍然有效"""
        return self.timer > 0
    
    def get_state(self) -> dict:
        """获取攻击状态（用于网络同步）"""
        return {
            "owner_id": self.owner_id,
            "attack_type": self.attack_type,
            "x": self.x,
            "y": self.y,
            "facing": self.facing,
            "damage": self.damage,
            "timer": self.timer,
            "duration": self.duration
        }
    
    @classmethod
    def from_state(cls, state: dict) -> 'Attack':
        """从状态创建攻击对象"""
        attack = cls(
            state["owner_id"],
            state["attack_type"],
            state["x"],
            state["y"],
            state["facing"],
            state["damage"]
        )
        attack.timer = state.get("timer", attack.timer)
        attack.duration = state.get("duration", attack.duration)
        return attack
    
    def draw(self, screen: pygame.Surface):
        """绘制攻击效果"""
        if not self.is_active():
            return
        
        attack_rect = self.get_rect()
        progress = 1.0 - (self.timer / max(1, self.duration))

        # 默认不画“矩形判定框”，避免红/黄框遮挡人物；需要调试时可在 config 打开
        if DEBUG_SHOW_ATTACK_HITBOX:
            # 根据攻击类型选择颜色
            if self.attack_type == "light":
                color = (255, 255, 200, 150)  # 淡黄色
            elif self.attack_type == "heavy":
                color = (255, 200, 0, 180)  # 橙色
            elif self.attack_type == "skill1":
                color = (0, 255, 255, 200)  # 青色
            elif self.attack_type == "skill2":
                color = (255, 0, 255, 220)  # 紫色
            else:
                color = (255, 255, 255, 100)

            attack_surface = pygame.Surface((attack_rect.width, attack_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(attack_surface, color, attack_surface.get_rect())
            screen.blit(attack_surface, attack_rect)
            pygame.draw.rect(screen, WHITE, attack_rect, 2)
            return
        
        # ====== 非调试模式：画“刀光/能量斩”而不是框 ======
        # 根据攻击类型选择颜色
        if self.attack_type == "light":
            base = (255, 255, 210)
        elif self.attack_type == "heavy":
            base = (255, 200, 80)
        elif self.attack_type == "skill1":
            base = (120, 255, 255)
        elif self.attack_type == "skill2":
            base = (255, 120, 255)
        else:
            base = (255, 255, 255)

        alpha = max(0, min(220, int(220 * (1.0 - progress))))

        # 画一条沿攻击方向的“斩击线”，位置取判定框中心
        cx = attack_rect.centerx
        cy = attack_rect.centery
        length = max(40, int(attack_rect.width * 0.65))
        thickness = 10 if self.attack_type in ["heavy", "skill2"] else 7

        if self.facing > 0:
            x1, y1 = cx - length // 2, cy
            x2, y2 = cx + length // 2, cy
        else:
            x1, y1 = cx + length // 2, cy
            x2, y2 = cx - length // 2, cy

        slash = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        pygame.draw.line(slash, (*base, alpha), (x1, y1), (x2, y2), thickness)
        # 高光
        pygame.draw.line(slash, (255, 255, 255, max(0, alpha - 60)), (x1, y1 - 2), (x2, y2 - 2), max(2, thickness // 3))
        screen.blit(slash, (0, 0))

