"""
格斗游戏世界管理类
管理所有游戏对象和逻辑
"""
import pygame  # type: ignore
from typing import Dict, List, Optional
from engine.config import *
from engine.fighter import Fighter, FighterState
from engine.attack import Attack


class FightingWorld:
    """格斗游戏世界类"""
    
    def __init__(self):
        """初始化格斗游戏世界"""
        self.fighters: Dict[int, Fighter] = {}  # player_id -> Fighter
        self.attacks: List[Attack] = []
        
        # 游戏状态
        self.game_started = False
        self.game_over = False
        self.winner_id = None
        self.game_timer = FIGHTING_GAME_DURATION * FPS  # 转换为帧数
        
        # 地面平台（简化处理，只有一个地面）
        self.ground_y = GROUND_Y
    
    def add_fighter(self, player_id: int) -> Fighter:
        """添加格斗角色"""
        if player_id in self.fighters:
            return self.fighters[player_id]
        
        # 根据玩家ID设置初始位置
        if player_id == 0:
            x = SCREEN_WIDTH // 4  # 左侧
        elif player_id == 1:
            x = SCREEN_WIDTH * 3 // 4  # 右侧
        else:
            x = SCREEN_WIDTH // 2
        
        y = self.ground_y - FIGHTER_HEIGHT // 2
        
        fighter = Fighter(x, y, player_id)
        self.fighters[player_id] = fighter
        return fighter
    
    def remove_fighter(self, player_id: int):
        """移除格斗角色"""
        if player_id in self.fighters:
            del self.fighters[player_id]
    
    def process_input(self, player_id: int, inputs: dict):
        """处理玩家输入"""
        if player_id not in self.fighters:
            return
        
        fighter = self.fighters[player_id]
        
        # 移动输入
        if inputs.get("move_left"):
            fighter.move_left()
        elif inputs.get("move_right"):
            fighter.move_right()
        else:
            fighter.stop_moving()
        
        # 跳跃
        if inputs.get("jump"):
            fighter.jump()
        
        # 下蹲
        if inputs.get("crouch"):
            fighter.crouch()
        
        # 攻击
        if inputs.get("light_attack"):
            if fighter.light_attack():
                # 创建攻击效果
                attack = Attack(
                    player_id,
                    "light",
                    fighter.x,
                    fighter.y,
                    fighter.facing,
                    LIGHT_ATTACK_DAMAGE
                )
                self.attacks.append(attack)
                # 获得能量
                fighter.energy = min(fighter.max_energy, fighter.energy + ENERGY_GAIN_ON_ATTACK)
        
        if inputs.get("heavy_attack"):
            if fighter.heavy_attack():
                attack = Attack(
                    player_id,
                    "heavy",
                    fighter.x,
                    fighter.y,
                    fighter.facing,
                    HEAVY_ATTACK_DAMAGE
                )
                self.attacks.append(attack)
                fighter.energy = min(fighter.max_energy, fighter.energy + ENERGY_GAIN_ON_ATTACK)
        
        # 防御
        if inputs.get("defend"):
            fighter.start_defending()
        else:
            fighter.stop_defending()
        
        # 技能
        if inputs.get("skill1"):
            if fighter.skill1():
                attack = Attack(
                    player_id,
                    "skill1",
                    fighter.x,
                    fighter.y,
                    fighter.facing,
                    SKILL1_DAMAGE
                )
                self.attacks.append(attack)
        
        if inputs.get("skill2"):
            if fighter.skill2():
                attack = Attack(
                    player_id,
                    "skill2",
                    fighter.x,
                    fighter.y,
                    fighter.facing,
                    SKILL2_DAMAGE
                )
                self.attacks.append(attack)
    
    def update(self):
        """更新游戏世界"""
        if not self.game_started or self.game_over:
            return
        
        # 更新游戏计时器
        self.game_timer -= 1
        if self.game_timer <= 0:
            self.game_timer = 0
            # 时间到，判定胜负
            self.check_game_over()
        
        # 更新所有角色
        for fighter in self.fighters.values():
            fighter.update()
        
        # 更新所有攻击
        for attack in self.attacks[:]:
            attack.update()
            if not attack.is_active():
                self.attacks.remove(attack)
        
        # 处理攻击碰撞
        self.handle_attack_collisions()
        
        # 处理角色碰撞（防止重叠）
        self.handle_fighter_collisions()
        
        # 检查游戏结束
        self.check_game_over()
    
    def handle_attack_collisions(self):
        """处理攻击碰撞"""
        for attack in self.attacks[:]:
            if not attack.is_active():
                continue
            
            attack_rect = attack.get_rect()
            
            for fighter_id, fighter in self.fighters.items():
                # 不能攻击自己
                if fighter_id == attack.owner_id:
                    continue
                
                # 检查是否已命中
                if attack.check_hit(fighter_id):
                    continue
                
                # 检查碰撞
                if fighter.get_rect().colliderect(attack_rect):
                    # 造成伤害
                    killed = fighter.take_damage(attack.damage, attack.facing)
                    
                    # 标记已命中
                    attack.mark_hit(fighter_id)
                    
                    # 击退效果
                    fighter.velocity_x += attack.facing * attack.knockback
                    
                    if killed:
                        # 攻击者获得能量
                        if attack.owner_id in self.fighters:
                            self.fighters[attack.owner_id].energy = min(
                                self.fighters[attack.owner_id].max_energy,
                                self.fighters[attack.owner_id].energy + ENERGY_GAIN_ON_ATTACK * 2
                            )
    
    def handle_fighter_collisions(self):
        """处理角色之间的碰撞"""
        fighter_list = list(self.fighters.values())
        for i, fighter1 in enumerate(fighter_list):
            if fighter1.health <= 0:
                continue
            
            for fighter2 in fighter_list[i+1:]:
                if fighter2.health <= 0:
                    continue
                
                if fighter1.get_rect().colliderect(fighter2.get_rect()):
                    # 简单的碰撞响应：互相推开
                    dx = fighter2.x - fighter1.x
                    if dx != 0:
                        # 根据位置推开
                        if abs(dx) < FIGHTER_WIDTH:
                            push = (FIGHTER_WIDTH - abs(dx)) / 2
                            if dx > 0:
                                fighter1.x -= push
                                fighter2.x += push
                            else:
                                fighter1.x += push
                                fighter2.x -= push
                            
                            # 限制在屏幕内
                            fighter1.x = max(FIGHTER_WIDTH // 2, min(SCREEN_WIDTH - FIGHTER_WIDTH // 2, fighter1.x))
                            fighter2.x = max(FIGHTER_WIDTH // 2, min(SCREEN_WIDTH - FIGHTER_WIDTH // 2, fighter2.x))
    
    def check_game_over(self):
        """检查游戏是否结束"""
        alive_fighters = [f for f in self.fighters.values() if f.health > 0]
        
        # 检查是否有玩家死亡
        if len(alive_fighters) == 1:
            self.game_over = True
            self.winner_id = alive_fighters[0].player_id
        elif len(alive_fighters) == 0:
            self.game_over = True
            self.winner_id = None  # 平局
        elif self.game_timer <= 0:
            # 时间到，生命值多者获胜
            self.game_over = True
            if len(alive_fighters) == 2:
                if alive_fighters[0].health > alive_fighters[1].health:
                    self.winner_id = alive_fighters[0].player_id
                elif alive_fighters[1].health > alive_fighters[0].health:
                    self.winner_id = alive_fighters[1].player_id
                else:
                    self.winner_id = None  # 平局
    
    def get_game_state(self) -> dict:
        """获取游戏状态（用于网络同步）"""
        fighters_state = {}
        for player_id, fighter in self.fighters.items():
            fighters_state[player_id] = fighter.get_state()
        
        attacks_state = []
        for attack in self.attacks:
            attacks_state.append(attack.get_state())
        
        return {
            "fighters": fighters_state,
            "attacks": attacks_state,
            "game_started": self.game_started,
            "game_over": self.game_over,
            "winner_id": self.winner_id,
            "game_timer": self.game_timer
        }
    
    def apply_game_state(self, state: dict):
        """应用游戏状态（用于客户端同步）"""
        # 更新角色状态
        fighters_state = state.get("fighters", {})
        for player_id_str, fighter_state in fighters_state.items():
            player_id = int(player_id_str) if isinstance(player_id_str, str) else player_id_str
            if player_id not in self.fighters:
                self.add_fighter(player_id)
            self.fighters[player_id].set_state(fighter_state)
        
        # 更新攻击状态
        attacks_state = state.get("attacks", [])
        self.attacks = []
        for attack_state in attacks_state:
            attack = Attack.from_state(attack_state)
            self.attacks.append(attack)
        
        # 更新游戏状态
        self.game_started = state.get("game_started", False)
        self.game_over = state.get("game_over", False)
        self.winner_id = state.get("winner_id")
        self.game_timer = state.get("game_timer", self.game_timer)
    
    def start_game(self):
        """开始游戏"""
        self.game_started = True
        self.game_over = False
        self.winner_id = None
        self.game_timer = FIGHTING_GAME_DURATION * FPS
        
        # 重置所有角色
        for fighter in self.fighters.values():
            fighter.health = fighter.max_health
            fighter.energy = 0
            fighter.defense_bar = DEFENSE_BAR_MAX
            
            # 重置位置
            if fighter.player_id == 0:
                fighter.x = SCREEN_WIDTH // 4
            elif fighter.player_id == 1:
                fighter.x = SCREEN_WIDTH * 3 // 4
            fighter.y = self.ground_y - FIGHTER_HEIGHT // 2
            fighter.velocity_x = 0
            fighter.velocity_y = 0
            fighter.state = FighterState.IDLE
        
        # 清空攻击
        self.attacks.clear()
    
    def reset_game(self):
        """重置游戏"""
        self.game_started = False
        self.game_over = False
        self.winner_id = None
        self.game_timer = FIGHTING_GAME_DURATION * FPS
        self.attacks.clear()
    
    def draw(self, screen: pygame.Surface):
        """绘制游戏世界"""
        # 绘制背景
        screen.fill((30, 30, 50))
        
        # 绘制网格背景
        grid_size = 40
        grid_color = (50, 50, 70)
        for x in range(0, SCREEN_WIDTH, grid_size):
            pygame.draw.line(screen, grid_color, (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, grid_size):
            pygame.draw.line(screen, grid_color, (0, y), (SCREEN_WIDTH, y), 1)
        
        # 绘制地面
        ground_rect = pygame.Rect(0, self.ground_y, SCREEN_WIDTH, SCREEN_HEIGHT - self.ground_y)
        pygame.draw.rect(screen, (60, 60, 80), ground_rect)
        pygame.draw.line(screen, WHITE, (0, self.ground_y), (SCREEN_WIDTH, self.ground_y), 2)
        
        # 绘制攻击效果
        for attack in self.attacks:
            attack.draw(screen)
        
        # 绘制角色
        for fighter in self.fighters.values():
            fighter.draw(screen)

