"""
格斗角色类
"""
import pygame  # type: ignore
import math
from engine.config import *


class FighterState:
    """角色状态枚举"""
    IDLE = "idle"
    MOVING = "moving"
    ATTACKING_LIGHT = "attacking_light"
    ATTACKING_HEAVY = "attacking_heavy"
    DEFENDING = "defending"
    HIT = "hit"
    SKILL1 = "skill1"
    SKILL2 = "skill2"
    JUMPING = "jumping"
    FALLING = "falling"


class Fighter:
    """格斗角色类"""
    
    def __init__(self, x: float, y: float, player_id: int):
        """
        初始化格斗角色
        :param x: X坐标
        :param y: Y坐标
        :param player_id: 玩家ID (0或1)
        """
        self.x = float(x)
        self.y = float(y)
        self.player_id = player_id
        
        # 基础属性
        self.facing = 1 if player_id == 0 else -1  # 1=右，-1=左
        self.health = FIGHTER_MAX_HEALTH
        self.max_health = FIGHTER_MAX_HEALTH
        self.energy = 0
        self.max_energy = FIGHTER_MAX_ENERGY
        
        # 状态
        self.state = FighterState.IDLE
        self.state_timer = 0
        
        # 物理属性
        self.velocity_x = 0.0
        self.velocity_y = 0.0
        self.on_ground = False
        
        # 移动速度（Enemy 可能会覆盖 self.speed）
        self.speed = FIGHTER_SPEED
        
        # 攻击相关
        self.attack_cooldown = 0
        self.current_attack = None
        
        # 防御相关
        self.defending = False
        self.defense_bar = DEFENSE_BAR_MAX
        
        # 受击相关
        self.hit_stun = 0
        self.invincible = 0  # 无敌时间
        
        # 颜色
        self.color = PLAYER_COLORS[player_id] if player_id < len(PLAYER_COLORS) else BLUE
    
    def move_left(self):
        """向左移动"""
        # 彻底避免“状态机锁死”：移动只受受击硬直影响
        if self.hit_stun > 0:
            return
        
        self.velocity_x = -float(getattr(self, "speed", FIGHTER_SPEED))
        self.facing = -1
        if self.state in [FighterState.IDLE, FighterState.DEFENDING]:
            self.state = FighterState.MOVING
    
    def move_right(self):
        """向右移动"""
        # 彻底避免“状态机锁死”：移动只受受击硬直影响
        if self.hit_stun > 0:
            return
        
        self.velocity_x = float(getattr(self, "speed", FIGHTER_SPEED))
        self.facing = 1
        if self.state in [FighterState.IDLE, FighterState.DEFENDING]:
            self.state = FighterState.MOVING
    
    def stop_moving(self):
        """停止移动"""
        # 不要在受击硬直期间强制停止移动（保持击退效果）
        if self.hit_stun > 0:
            return
        
        self.velocity_x = 0
        if self.state == FighterState.MOVING:
            self.state = FighterState.IDLE
    
    def jump(self):
        """跳跃"""
        # 跳跃只受受击硬直影响
        if self.hit_stun > 0:
            return
        
        if self.on_ground:
            self.velocity_y = -FIGHTER_JUMP_POWER
            self.on_ground = False
            self.state = FighterState.JUMPING
            animator = getattr(self, "animator", None)
            if animator is not None:
                try:
                    from engine.animation import ClipSpec
                    animator.play(ClipSpec(name="jump", fps=14, loop=False), restart=True)
                except Exception:
                    pass
    
    def crouch(self):
        """下蹲"""
        if self.on_ground and self.state not in [FighterState.ATTACKING_LIGHT, FighterState.ATTACKING_HEAVY,
                                                  FighterState.SKILL1, FighterState.SKILL2, FighterState.HIT]:
            # 下蹲可以用于防御
            pass
    
    def light_attack(self):
        """轻攻击"""
        if (self.attack_cooldown <= 0 and 
            self.state not in [FighterState.ATTACKING_LIGHT, FighterState.ATTACKING_HEAVY,
                              FighterState.SKILL1, FighterState.SKILL2, FighterState.HIT, FighterState.DEFENDING] and
            self.hit_stun <= 0):
            self.state = FighterState.ATTACKING_LIGHT
            self.state_timer = LIGHT_ATTACK_COOLDOWN
            self.attack_cooldown = LIGHT_ATTACK_COOLDOWN
            self.current_attack = "light"
            # 只在攻击开始时停止移动，攻击后半段可以移动
            self.velocity_x = 0
            
            # 动画：仅当存在 animator 时播放 light，并用 hit_frame 做“出手帧”
            animator = getattr(self, "animator", None)
            if animator is not None:
                try:
                    from engine.animation import ClipSpec
                    # light：出手帧建议 1–2，这里设为 2（更贴近挥到的瞬间）
                    animator.play(ClipSpec(name="light", fps=14, loop=False, hit_frame=2), restart=True)
                except Exception:
                    pass
            return True
        return False
    
    def heavy_attack(self):
        """重攻击"""
        if (self.attack_cooldown <= 0 and 
            self.state not in [FighterState.ATTACKING_LIGHT, FighterState.ATTACKING_HEAVY,
                              FighterState.SKILL1, FighterState.SKILL2, FighterState.HIT, FighterState.DEFENDING] and
            self.hit_stun <= 0):
            self.state = FighterState.ATTACKING_HEAVY
            self.state_timer = HEAVY_ATTACK_COOLDOWN
            self.attack_cooldown = HEAVY_ATTACK_COOLDOWN
            self.current_attack = "heavy"
            # 只在攻击开始时停止移动，攻击后半段可以移动
            self.velocity_x = 0

            # 动画：仅当存在 animator 时播放 heavy，并用 hit_frame 做“出手帧”
            animator = getattr(self, "animator", None)
            if animator is not None:
                try:
                    from engine.animation import ClipSpec
                    # heavy：出手帧建议 2–4，这里设为 3
                    animator.play(ClipSpec(name="heavy", fps=12, loop=False, hit_frame=3), restart=True)
                except Exception:
                    pass
            return True
        return False
    
    def start_defending(self):
        """开始防御"""
        if (self.state not in [FighterState.ATTACKING_LIGHT, FighterState.ATTACKING_HEAVY,
                               FighterState.SKILL1, FighterState.SKILL2, FighterState.HIT] and
            self.defense_bar > 0):
            self.defending = True
            if self.state == FighterState.IDLE:
                self.state = FighterState.DEFENDING
    
    def stop_defending(self):
        """停止防御"""
        self.defending = False
        if self.state == FighterState.DEFENDING:
            self.state = FighterState.IDLE
    
    def skill1(self):
        """技能1"""
        if (self.energy >= SKILL1_ENERGY_COST and 
            self.attack_cooldown <= 0 and
            self.state not in [FighterState.ATTACKING_LIGHT, FighterState.ATTACKING_HEAVY,
                              FighterState.SKILL1, FighterState.SKILL2, FighterState.HIT]):
            self.energy -= SKILL1_ENERGY_COST
            self.state = FighterState.SKILL1
            self.state_timer = SKILL1_COOLDOWN
            self.attack_cooldown = SKILL1_COOLDOWN
            self.current_attack = "skill1"
            self.velocity_x = 0
            return True
        return False
    
    def skill2(self):
        """技能2"""
        if (self.energy >= SKILL2_ENERGY_COST and 
            self.attack_cooldown <= 0 and
            self.state not in [FighterState.ATTACKING_LIGHT, FighterState.ATTACKING_HEAVY,
                              FighterState.SKILL1, FighterState.SKILL2, FighterState.HIT]):
            self.energy -= SKILL2_ENERGY_COST
            self.state = FighterState.SKILL2
            self.state_timer = SKILL2_COOLDOWN
            self.attack_cooldown = SKILL2_COOLDOWN
            self.current_attack = "skill2"
            self.velocity_x = 0
            return True
        return False
    
    def take_damage(self, damage: int, attacker_facing: int = 0):
        """
        受到伤害
        :param damage: 伤害值
        :param attacker_facing: 攻击者面向方向（用于击退）
        :return: 是否死亡
        """
        if self.invincible > 0:
            return False
        
        # 防御时减少伤害
        actual_damage = damage
        if self.defending and self.defense_bar > 0:
            actual_damage = int(damage * DEFENSE_DAMAGE_REDUCTION)
            self.defense_bar -= damage * 0.5  # 防御条消耗
            if self.defense_bar < 0:
                self.defense_bar = 0
        
        self.health -= actual_damage
        if self.health < 0:
            self.health = 0
        
        # 获得能量
        self.energy = min(self.max_energy, self.energy + ENERGY_GAIN_ON_HIT)
        
        # 受击状态
        if self.health > 0:
            self.state = FighterState.HIT
            self.hit_stun = 20
            self.state_timer = 20  # 设置状态计时器，确保状态正确持续
            self.invincible = 30
            self.defending = False
            
            animator = getattr(self, "animator", None)
            if animator is not None:
                try:
                    from engine.animation import ClipSpec
                    animator.play(ClipSpec(name="hit", fps=14, loop=False), restart=True)
                except Exception:
                    pass
            
            # 击退效果
            if attacker_facing != 0:
                self.velocity_x = attacker_facing * 3
        
        return self.health <= 0
    
    def get_attack_damage(self) -> int:
        """获取当前攻击的伤害值"""
        if self.current_attack == "light":
            return LIGHT_ATTACK_DAMAGE
        elif self.current_attack == "heavy":
            return HEAVY_ATTACK_DAMAGE
        elif self.current_attack == "skill1":
            return SKILL1_DAMAGE
        elif self.current_attack == "skill2":
            return SKILL2_DAMAGE
        return 0
    
    def get_attack_range(self) -> float:
        """获取当前攻击范围"""
        if self.current_attack in ["light", "heavy", "skill1", "skill2"]:
            return ATTACK_RANGE
        return 0
    
    def can_attack(self, other: 'Fighter') -> bool:
        """检查是否可以攻击到目标"""
        if self.current_attack is None:
            return False
        
        # 计算距离
        dx = other.x - self.x
        distance = abs(dx)
        
        # 检查是否在攻击范围内
        if distance > self.get_attack_range():
            return False
        
        # 检查是否面向目标
        if (dx > 0 and self.facing < 0) or (dx < 0 and self.facing > 0):
            return False
        
        # 检查攻击时机（攻击状态的前半段）
        if self.state_timer > self.attack_cooldown * 0.6:
            return True
        
        return False
    
    def update(self):
        """更新角色状态"""
        # 更新冷却时间
        if self.attack_cooldown > 0:
            self.attack_cooldown -= 1
        
        if self.hit_stun > 0:
            self.hit_stun -= 1
        
        if self.invincible > 0:
            self.invincible -= 1
        
        # 更新状态计时器
        if self.state_timer > 0:
            self.state_timer -= 1
        
        # 检查状态转换（在hit_stun结束后才允许状态转换）
        if self.state == FighterState.HIT:
            # 受击状态：只有当hit_stun归零时才恢复
            if self.hit_stun <= 0:
                self.state = FighterState.IDLE
                self.state_timer = 0
                # 确保可以立即移动
                self.velocity_x = 0
        elif self.state_timer <= 0:
            # 其他状态：状态计时器归零时恢复
            if self.state in [FighterState.ATTACKING_LIGHT, FighterState.ATTACKING_HEAVY,
                             FighterState.SKILL1, FighterState.SKILL2]:
                self.current_attack = None
                # 攻击结束后，如果玩家正在输入移动，立即允许移动
                # 状态会在下一帧根据输入更新
                self.state = FighterState.IDLE
                self.state_timer = 0
        
        # 物理更新
        # 重力
        if not self.on_ground:
            self.velocity_y += FIGHTER_GRAVITY
        
        # 更新位置
        self.x += self.velocity_x
        self.y += self.velocity_y
        
        # 边界检测
        if self.x < FIGHTER_WIDTH // 2:
            self.x = FIGHTER_WIDTH // 2
            self.velocity_x = 0
        elif self.x > SCREEN_WIDTH - FIGHTER_WIDTH // 2:
            self.x = SCREEN_WIDTH - FIGHTER_WIDTH // 2
            self.velocity_x = 0
        
        # 地面检测
        if self.y >= GROUND_Y - FIGHTER_HEIGHT:
            self.y = GROUND_Y - FIGHTER_HEIGHT
            self.velocity_y = 0
            self.on_ground = True
            if self.state in [FighterState.JUMPING, FighterState.FALLING]:
                self.state = FighterState.IDLE
        else:
            self.on_ground = False
            if self.velocity_y > 0:
                self.state = FighterState.FALLING
        
        # 防御条恢复
        if not self.defending and self.defense_bar < DEFENSE_BAR_MAX:
            self.defense_bar = min(DEFENSE_BAR_MAX, self.defense_bar + DEFENSE_RECOVER_RATE)
        
        # 能量上限
        self.energy = min(self.max_energy, self.energy)

        # ========= 动画推进与状态切换（仅当 animator 存在时生效） =========
        animator = getattr(self, "animator", None)
        if animator is not None:
            try:
                from engine.animation import ClipSpec
                # 根据状态选择动画（缺帧会自动不播放）
                if self.state == FighterState.HIT:
                    # 已在 take_damage 里触发 hit，这里只推进
                    pass
                elif self.state in [FighterState.ATTACKING_HEAVY, FighterState.ATTACKING_LIGHT]:
                    # attack 在 attack 方法里触发，这里只推进
                    pass
                elif self.state in [FighterState.SKILL1, FighterState.SKILL2, FighterState.JUMPING]:
                    # 这些状态下通常是一次性动作（远程/跳跃等），避免被 idle/run 覆盖
                    pass
                else:
                    moving = abs(self.velocity_x) > 0.1
                    if moving:
                        animator.play(ClipSpec(name="run", fps=12, loop=True), restart=False)
                    else:
                        animator.play(ClipSpec(name="idle", fps=10, loop=True), restart=False)
                animator.update()
            except Exception:
                pass
    
    def get_rect(self) -> pygame.Rect:
        """获取碰撞矩形"""
        return pygame.Rect(
            int(self.x - FIGHTER_WIDTH // 2),
            int(self.y - FIGHTER_HEIGHT // 2),
            FIGHTER_WIDTH,
            FIGHTER_HEIGHT
        )
    
    def get_attack_rect(self) -> pygame.Rect:
        """获取攻击判定矩形"""
        if self.current_attack is None:
            return None
        
        attack_range = self.get_attack_range()
        if self.facing > 0:  # 面向右
            return pygame.Rect(
                int(self.x),
                int(self.y - FIGHTER_HEIGHT // 2),
                int(attack_range),
                FIGHTER_HEIGHT
            )
        else:  # 面向左
            return pygame.Rect(
                int(self.x - attack_range),
                int(self.y - FIGHTER_HEIGHT // 2),
                int(attack_range),
                FIGHTER_HEIGHT
            )
    
    def get_state(self) -> dict:
        """获取角色状态（用于网络同步）"""
        return {
            "x": self.x,
            "y": self.y,
            "facing": self.facing,
            "health": self.health,
            "energy": self.energy,
            "state": self.state,
            "velocity_x": self.velocity_x,
            "velocity_y": self.velocity_y,
            "on_ground": self.on_ground,
            "defense_bar": self.defense_bar,
            "defending": self.defending,
            "current_attack": self.current_attack,
            "state_timer": self.state_timer,
            "player_id": self.player_id
        }
    
    def set_state(self, state: dict):
        """设置角色状态（用于网络同步）"""
        self.x = state.get("x", self.x)
        self.y = state.get("y", self.y)
        self.facing = state.get("facing", self.facing)
        self.health = state.get("health", self.health)
        self.energy = state.get("energy", self.energy)
        self.state = state.get("state", self.state)
        self.velocity_x = state.get("velocity_x", self.velocity_x)
        self.velocity_y = state.get("velocity_y", self.velocity_y)
        self.on_ground = state.get("on_ground", self.on_ground)
        self.defense_bar = state.get("defense_bar", self.defense_bar)
        self.defending = state.get("defending", self.defending)
        self.current_attack = state.get("current_attack", self.current_attack)
        self.state_timer = state.get("state_timer", self.state_timer)
    
    def draw(self, screen: pygame.Surface):
        """绘制角色"""
        if self.health <= 0:
            return
        
        # 无敌时闪烁效果
        if self.invincible > 0 and (self.invincible // 3) % 2 == 0:
            return
        
        center_x = int(self.x)
        center_y = int(self.y)

        # 渲染尺寸（仅视觉放大，不影响碰撞）
        scale = max(1, int(FIGHTER_RENDER_SCALE))
        render_w = int(FIGHTER_WIDTH * scale)
        render_h = int(FIGHTER_HEIGHT * scale)

        # 角色绘制区域（以 x/y 为中心）
        fighter_rect = pygame.Rect(
            int(self.x - render_w // 2),
            int(self.y - render_h // 2),
            render_w,
            render_h
        )

        # 1) 优先使用动画帧（仅测试 swordsman 时会有）
        sprite = None
        animator = getattr(self, "animator", None)
        if animator is not None:
            try:
                frame = animator.get_frame()
                if frame is not None:
                    # 动画帧默认按“朝右”资源制作，这里按 facing 做左右翻转
                    sprite = pygame.transform.flip(frame, True, False) if self.facing < 0 else frame
            except Exception:
                sprite = None

        # 2) 再使用静态职业/敌人图片，否则回退矩形
        if sprite is None:
            # 优先使用职业图片（Player 有 class_name），否则尝试敌人图片（Enemy 有 enemy_type）
            class_name = getattr(self, "class_name", None)
            if isinstance(class_name, str) and class_name:
                try:
                    from engine.sprites import load_character_sprite
                    sprite = load_character_sprite(class_name, (render_w, render_h), self.facing)
                except Exception:
                    sprite = None
            else:
                # Enemy：允许用 sprite_key 覆盖外观（例如把所有敌人都渲染成 boss）
                enemy_key = getattr(self, "sprite_key", None)
                enemy_type = enemy_key if isinstance(enemy_key, str) and enemy_key else getattr(self, "enemy_type", None)
                if isinstance(enemy_type, str) and enemy_type:
                    try:
                        from engine.sprites import load_enemy_sprite
                        sprite = load_enemy_sprite(enemy_type, (render_w, render_h), self.facing)
                    except Exception:
                        sprite = None
        
        # 根据状态改变颜色
        draw_color = self.color
        if self.state == FighterState.DEFENDING:
            draw_color = tuple(min(255, c + 50) for c in self.color)  # 防御时变亮
        elif self.state == FighterState.HIT:
            draw_color = RED  # 受击时变红
        elif self.state in [FighterState.ATTACKING_LIGHT, FighterState.ATTACKING_HEAVY,
                           FighterState.SKILL1, FighterState.SKILL2]:
            draw_color = YELLOW  # 攻击时变黄
        
        # 绘制主体
        if sprite is not None:
            screen.blit(sprite, fighter_rect.topleft)
        else:
            pygame.draw.rect(screen, draw_color, fighter_rect)
            pygame.draw.rect(screen, BLACK, fighter_rect, 2)

        # 角色状态遮罩（默认关闭，避免出现红/黄大色块）
        if DEBUG_SHOW_STATE_OVERLAY:
            if self.state == FighterState.HIT:
                overlay = pygame.Surface((fighter_rect.width, fighter_rect.height), pygame.SRCALPHA)
                overlay.fill((255, 60, 60, 90))
                screen.blit(overlay, fighter_rect.topleft)
            elif self.state in [FighterState.ATTACKING_LIGHT, FighterState.ATTACKING_HEAVY,
                               FighterState.SKILL1, FighterState.SKILL2]:
                overlay = pygame.Surface((fighter_rect.width, fighter_rect.height), pygame.SRCALPHA)
                overlay.fill((255, 220, 60, 60))
                screen.blit(overlay, fighter_rect.topleft)
        
        # 绘制面向指示器（仅在回退矩形时绘制，避免图片模式出现“白点/调试感”）
        if sprite is None:
            indicator_x = center_x + (render_w // 2 + 5) * self.facing
            pygame.draw.circle(screen, WHITE, (indicator_x, center_y), 5)
        
        # 绘制攻击范围（调试用，可选）：默认关闭，避免出现“大黑框/大黄框”
        if False and self.current_attack:
            attack_rect = self.get_attack_rect()
            if attack_rect:
                pygame.draw.rect(screen, (255, 255, 0, 100), attack_rect, 2)
        
        # 绘制玩家ID
        try:
            from ui.font_utils import get_font
            font = get_font(20)
        except ImportError:
            font = pygame.font.Font(None, 20)
        
        id_text = font.render(f"P{self.player_id + 1}", True, WHITE)
        text_rect = id_text.get_rect(center=(center_x, center_y - render_h // 2 - 15))
        screen.blit(id_text, text_rect)

