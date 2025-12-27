"""
敌人系统 - DNF风格
实现多种敌人类型、AI、受击反馈
"""
import random
import math
from typing import Optional
from engine.fighter import Fighter, FighterState
from engine.config import *
from engine.bullet import Bullet


class EnemyType:
    """敌人类型枚举"""
    GOBLIN = "goblin"        # 哥布林（近战）
    ZOMBIE = "zombie"        # 僵尸（近战）
    ARCHER = "archer"        # 弓箭手（远程）
    MAGE = "mage"            # 法师（远程）
    BAT = "bat"              # 蝙蝠（飞行）
    DRAGON = "dragon"        # 飞龙（飞行）
    ELITE = "elite"          # 精英敌人
    BOSS = "boss"            # Boss


class EnemyState:
    """敌人状态枚举"""
    IDLE = "idle"
    PATROL = "patrol"
    CHASE = "chase"
    ATTACK = "attack"
    RETREAT = "retreat"
    SKILL = "skill"
    HIT = "hit"
    DEAD = "dead"


class Enemy(Fighter):
    """敌人类 - 基于Fighter扩展"""
    
    def __init__(self, x: float, y: float, enemy_type: str, floor: int = 1):
        """
        初始化敌人
        :param x: X坐标
        :param y: Y坐标
        :param enemy_type: 敌人类型
        :param floor: 所在层数（影响属性）
        """
        super().__init__(x, y, 1)  # 敌人ID固定为1
        
        self.enemy_type = enemy_type
        self.floor = floor

        # 渲染外观 key（默认跟 enemy_type 一致；可被外部覆盖）
        self.sprite_key = enemy_type
        self.animator = None

        # 远程攻击（与玩家类似：用动画出手帧触发发射）
        self._pending_shot = False
        
        # 根据类型和层数设置属性
        self._init_enemy_attributes()
        
        # AI状态
        self.ai_state = EnemyState.IDLE
        self.ai_timer = 0
        self.patrol_timer = 0
        self.attack_cooldown = 0
        
        # 目标（玩家）
        self.target: Optional[Fighter] = None
        
        # 受击反馈
        self.hit_stun = 0
        self.knockback_x = 0
        self.knockback_y = 0
        self.is_floating = False  # 是否浮空
        self.is_down = False  # 是否倒地
        
        # 射击相关（远程敌人）
        self.shoot_cooldown = 0
        self.shoot_delay = 90
        
        # Boss相关
        self.is_boss = enemy_type == EnemyType.BOSS
        self.phase = 1  # Boss阶段
        self.phase_threshold = 0.5  # 阶段切换阈值（50%血量）

    def init_animator(self, game_fps: int = FPS):
        """初始化敌人动画（若帧图存在才启用）"""
        try:
            import os
            from engine.animation import Animator
            from engine.config import FIGHTER_WIDTH, FIGHTER_HEIGHT, FIGHTER_RENDER_SCALE

            key = getattr(self, "sprite_key", None) or self.enemy_type
            folder = os.path.join(
                os.path.abspath(os.path.join(os.path.dirname(__file__), "..")),
                "assets",
                "images",
                "enemies",
                str(key),
            )
            render_w = int(FIGHTER_WIDTH * max(1, int(FIGHTER_RENDER_SCALE)))
            render_h = int(FIGHTER_HEIGHT * max(1, int(FIGHTER_RENDER_SCALE)))
            anim = Animator(folder, (render_w, render_h), game_fps=game_fps)
            if anim.has_clip("idle"):
                self.animator = anim
        except Exception:
            self.animator = None

    def ranged_attack(self) -> bool:
        """发起远程攻击（播放 ranged 动画，出手帧触发发射）"""
        if self.shoot_cooldown > 0 or self.health <= 0:
            return False
        self._pending_shot = True
        self.shoot_cooldown = self.shoot_delay

        # 复用状态，避免 idle/run 覆盖动画
        self.state = FighterState.SKILL1
        self.state_timer = max(10, self.shoot_delay // 2)

        animator = getattr(self, "animator", None)
        if animator is not None and animator.has_clip("ranged"):
            try:
                from engine.animation import ClipSpec
                # ranged：建议 2–3，这里默认 2
                animator.play(ClipSpec(name="ranged", fps=12, loop=False, hit_frame=2), restart=True)
            except Exception:
                pass
        return True

    def pop_ranged_bullet(self) -> Optional[Bullet]:
        """若远程动画到出手帧，返回应发射的子弹"""
        if not self._pending_shot or self.health <= 0:
            return None
        animator = getattr(self, "animator", None)
        # 有动画：到出手帧再发射
        if animator is not None and animator.has_clip("ranged"):
            try:
                if not animator.pop_hit_event():
                    return None
            except Exception:
                return None
        # 无动画：立即发射一次
        self._pending_shot = False
        return self._shoot_at_target()
    
    def _init_enemy_attributes(self):
        """初始化敌人属性"""
        # 基础属性（根据层数增长）
        health_multiplier = ENEMY_HEALTH_GROWTH ** (self.floor - 1)
        damage_multiplier = ENEMY_DAMAGE_GROWTH ** (self.floor - 1)
        
        if self.enemy_type == EnemyType.GOBLIN:
            self.max_health = int(ENEMY_BASE_HEALTH * health_multiplier * 0.8)
            self.base_damage = int(ENEMY_BASE_DAMAGE * damage_multiplier * 0.8)
            self.speed = FIGHTER_SPEED + 1
            self.color = GREEN
            self.attack_range = ATTACK_RANGE
        elif self.enemy_type == EnemyType.ZOMBIE:
            self.max_health = int(ENEMY_BASE_HEALTH * health_multiplier * 1.2)
            self.base_damage = int(ENEMY_BASE_DAMAGE * damage_multiplier * 1.0)
            self.speed = FIGHTER_SPEED - 1
            self.color = DARK_GREEN
            self.attack_range = ATTACK_RANGE
        elif self.enemy_type == EnemyType.ARCHER:
            self.max_health = int(ENEMY_BASE_HEALTH * health_multiplier * 0.7)
            self.base_damage = int(ENEMY_BASE_DAMAGE * damage_multiplier * 0.9)
            self.speed = FIGHTER_SPEED
            self.color = BROWN
            self.attack_range = 300  # 远程攻击范围
        elif self.enemy_type == EnemyType.MAGE:
            self.max_health = int(ENEMY_BASE_HEALTH * health_multiplier * 0.6)
            self.base_damage = int(ENEMY_BASE_DAMAGE * damage_multiplier * 1.1)
            self.speed = FIGHTER_SPEED - 1
            self.color = PURPLE
            self.attack_range = 350
        elif self.enemy_type == EnemyType.BAT:
            self.max_health = int(ENEMY_BASE_HEALTH * health_multiplier * 0.5)
            self.base_damage = int(ENEMY_BASE_DAMAGE * damage_multiplier * 0.7)
            self.speed = FIGHTER_SPEED + 2
            self.color = GRAY
            self.attack_range = ATTACK_RANGE
            self.flying = True
        elif self.enemy_type == EnemyType.DRAGON:
            self.max_health = int(ENEMY_BASE_HEALTH * health_multiplier * 1.5)
            self.base_damage = int(ENEMY_BASE_DAMAGE * damage_multiplier * 1.3)
            self.speed = FIGHTER_SPEED + 1
            self.color = RED
            self.attack_range = 400
            self.flying = True
        elif self.enemy_type == EnemyType.ELITE:
            # 精英敌人是强化版的普通敌人
            base_type = random.choice([EnemyType.GOBLIN, EnemyType.ZOMBIE, EnemyType.ARCHER])
            self.max_health = int(ENEMY_BASE_HEALTH * health_multiplier * 2.0)
            self.base_damage = int(ENEMY_BASE_DAMAGE * damage_multiplier * 1.5)
            self.speed = FIGHTER_SPEED + 2
            self.color = ORANGE
            self.attack_range = ATTACK_RANGE + 50
        elif self.enemy_type == EnemyType.BOSS:
            self.max_health = int(ENEMY_BASE_HEALTH * health_multiplier * 5.0)
            self.base_damage = int(ENEMY_BASE_DAMAGE * damage_multiplier * 2.0)
            self.speed = FIGHTER_SPEED
            self.color = PURPLE
            self.attack_range = ATTACK_RANGE + 100
        
        self.health = self.max_health
    
    def set_target(self, target: Fighter):
        """设置目标（玩家）"""
        self.target = target
    
    def update_ai(self):
        """更新AI行为"""
        if self.health <= 0:
            self.ai_state = EnemyState.DEAD
            return
        
        if not self.target:
            return
        
        # 计算到目标的距离
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        distance = math.sqrt(dx * dx + dy * dy)
        
        # 更新计时器
        self.ai_timer += 1
        self.attack_cooldown = max(0, self.attack_cooldown - 1)
        self.shoot_cooldown = max(0, self.shoot_cooldown - 1)
        
        # Boss多阶段系统
        if self.is_boss:
            health_ratio = self.health / self.max_health
            if health_ratio < self.phase_threshold and self.phase == 1:
                self.phase = 2
                # 进入第二阶段，增强能力
                self.speed += 1
                self.attack_cooldown = 0
        
        # AI状态机
        if self.ai_state == EnemyState.IDLE:
            self._ai_idle(distance)
        elif self.ai_state == EnemyState.PATROL:
            self._ai_patrol(distance, dx)
        elif self.ai_state == EnemyState.CHASE:
            self._ai_chase(distance, dx, dy)
        elif self.ai_state == EnemyState.ATTACK:
            self._ai_attack(distance, dx)
        elif self.ai_state == EnemyState.RETREAT:
            self._ai_retreat(distance, dx)
        elif self.ai_state == EnemyState.HIT:
            self._ai_hit()
    
    def _ai_idle(self, distance: float):
        """待机状态"""
        if distance < 400:  # 发现玩家
            self.ai_state = EnemyState.CHASE
        elif self.ai_timer > 60:
            self.ai_state = EnemyState.PATROL
            self.ai_timer = 0
    
    def _ai_patrol(self, distance: float, dx: float):
        """巡逻状态"""
        if distance < 400:
            self.ai_state = EnemyState.CHASE
        else:
            # 随机移动
            if self.ai_timer % 60 < 30:
                if dx > 0:
                    self.move_right()
                else:
                    self.move_left()
            else:
                self.stop_moving()
            
            if self.ai_timer > 120:
                self.ai_state = EnemyState.IDLE
                self.ai_timer = 0
    
    def _ai_chase(self, distance: float, dx: float, dy: float):
        """追击状态"""
        # 根据敌人类型选择行为
        if self.enemy_type in [EnemyType.ARCHER, EnemyType.MAGE]:
            # 远程敌人保持距离
            if distance < 200:
                self.ai_state = EnemyState.RETREAT
            elif distance > 300:
                # 接近玩家
                if dx > 0:
                    self.move_right()
                else:
                    self.move_left()
            else:
                # 在攻击范围内，准备攻击
                if self.shoot_cooldown <= 0:
                    self.ai_state = EnemyState.ATTACK
        elif self.enemy_type in [EnemyType.BAT, EnemyType.DRAGON]:
            # 飞行敌人
            if distance < self.attack_range:
                if self.attack_cooldown <= 0:
                    self.ai_state = EnemyState.ATTACK
            else:
                # 接近玩家
                if dx > 0:
                    self.move_right()
                else:
                    self.move_left()
                # 飞行敌人可以上下移动
                if abs(dy) > 50:
                    if dy > 0:
                        self.velocity_y = -1
                    else:
                        self.velocity_y = 1
        else:
            # 近战敌人
            if distance < self.attack_range:
                if self.attack_cooldown <= 0:
                    self.ai_state = EnemyState.ATTACK
            else:
                # 接近玩家
                if dx > 0:
                    self.move_right()
                else:
                    self.move_left()
    
    def _ai_attack(self, distance: float, dx: float):
        """攻击状态"""
        # 确保面向目标
        if dx > 0:
            self.facing = 1
        else:
            self.facing = -1
        
        if self.enemy_type in [EnemyType.ARCHER, EnemyType.MAGE, EnemyType.DRAGON, EnemyType.BOSS, EnemyType.ELITE]:
            # 远程攻击（统一走 ranged_attack，由世界在出手帧生成子弹）
            if self.shoot_cooldown <= 0:
                self.ranged_attack()
        else:
            # 近战攻击
            if self.attack_cooldown <= 0:
                if random.random() < 0.6:
                    self.light_attack()
                else:
                    self.heavy_attack()
                self.attack_cooldown = 30
        
        # 攻击后返回追击状态
        if self.ai_timer > 20:
            self.ai_state = EnemyState.CHASE
            self.ai_timer = 0
    
    def _ai_retreat(self, distance: float, dx: float):
        """撤退状态"""
        # 远离玩家
        if dx > 0:
            self.move_left()
        else:
            self.move_right()
        
        if distance > 300:
            self.ai_state = EnemyState.CHASE
    
    def _ai_hit(self):
        """受击状态"""
        self.hit_stun -= 1
        if self.hit_stun <= 0:
            self.ai_state = EnemyState.CHASE
    
    def _shoot_at_target(self) -> Optional[Bullet]:
        """向目标射击"""
        if not self.target:
            return None
        
        dx = self.target.x - self.x
        dy = self.target.y - self.y
        angle = math.degrees(math.atan2(dx, -dy))
        
        bullet = Bullet(self.x, self.y, angle, self.player_id)
        bullet.color = self.color
        return bullet
    
    def take_damage(self, damage: int, attacker_facing: int = 0, knockback: float = 0):
        """
        受到伤害（重写父类方法，添加受击反馈）
        :param damage: 伤害值
        :param attacker_facing: 攻击者面向方向
        :param knockback: 击退力度
        """
        if self.invincible > 0:
            return False
        
        old_health = self.health
        result = super().take_damage(damage, attacker_facing)
        
        # 受击反馈
        if self.health < old_health:
            self.hit_stun = 15
            self.ai_state = EnemyState.HIT
            
            # 击退效果
            if knockback > 0:
                self.knockback_x = attacker_facing * knockback
                self.velocity_x += self.knockback_x
            
            # 浮空效果（如果伤害足够大）
            if damage > 30:
                self.is_floating = True
                self.velocity_y = -5
        
        return result
    
    def update(self):
        """更新敌人状态"""
        # 更新AI
        self.update_ai()
        
        # 更新父类状态
        super().update()
        
        # 处理击退
        if abs(self.knockback_x) > 0.1:
            self.knockback_x *= 0.9
        else:
            self.knockback_x = 0
        
        # 处理浮空
        if self.is_floating:
            if self.on_ground:
                self.is_floating = False
        
        # 处理倒地
        if self.is_down:
            if self.on_ground and self.velocity_y == 0:
                # 可以起身
                if self.ai_timer > 30:
                    self.is_down = False
                    self.ai_state = EnemyState.CHASE
    
    def get_attack_damage(self) -> int:
        """获取攻击伤害"""
        base_damage = super().get_attack_damage()
        if base_damage == 0:
            return self.base_damage
        return base_damage

