"""
DNF风格游戏世界管理类
整合玩家、敌人、战斗、掉落等系统
"""
import random
import math
from typing import List, Optional, Dict
from engine.config import *
from engine.player import Player
from engine.enemy import Enemy, EnemyType
from engine.attack import Attack
from engine.bullet import Bullet
from engine.combo import ComboSystem
from engine.drop import DropSystem
from engine.effects import EffectManager


class DNFWorld:
    """DNF风格游戏世界类"""
    
    def __init__(self, player: Player):
        """
        初始化游戏世界
        :param player: 玩家对象
        """
        self.player = player
        self.combo_system = ComboSystem()
        self.drop_system = DropSystem()
        self.effects = EffectManager()
        
        # 音效事件队列（由主程序消费：("sfx_name", {})）
        self.audio_events: list[tuple[str, dict]] = []
        
        # 游戏对象
        self.enemies: List[Enemy] = []
        self.attacks: List[Attack] = []
        self.bullets: List[Bullet] = []
        
        # 对战模式：回合计数
        self.round = 1  # 当前回合数
        
        # 游戏数据
        self.score = 0
        self.kills = 0
        self.frame_count = 0
        
        # 暴击率
        self.crit_chance = 0.1  # 10%基础暴击率
        
        # 下一个敌人生成计时器（打败敌人后延迟生成）
        self.next_enemy_spawn_timer = 0
        
        # 是否正在等待下一轮（显示胜利提示）
        self.waiting_for_next_round = False
        self.round_end_timer = 0
    
    def start_battle(self):
        """开始对战（生成第一个敌人）"""
        self.round = 1
        self.enemies.clear()
        self._spawn_enemy_for_round()
    
    def _spawn_enemy_for_round(self):
        """为当前回合生成敌人"""
        self.enemies.clear()
        
        # 根据回合数选择敌人类型
        if self.round <= 3:
            # 前3回合：普通敌人
            enemy_types = [EnemyType.GOBLIN, EnemyType.ZOMBIE, EnemyType.ARCHER]
            enemy_type = random.choice(enemy_types)
        elif self.round <= 6:
            # 4-6回合：普通+精英
            enemy_types = [EnemyType.GOBLIN, EnemyType.ZOMBIE, EnemyType.ARCHER, EnemyType.ELITE]
            enemy_type = random.choice(enemy_types)
        elif self.round % 5 == 0:
            # 每5回合：Boss
            enemy_type = EnemyType.BOSS
        else:
            # 其他回合：精英
            enemy_type = EnemyType.ELITE
        
        enemy = self._create_enemy(enemy_type, self.round)
        self.enemies.append(enemy)
    
    def _create_enemy(self, enemy_type: str, round_num: int = 1) -> Enemy:
        """创建敌人"""
        # 敌人生成在右侧（玩家在左侧）
        x = SCREEN_WIDTH * 3 // 4
        y = GROUND_Y - FIGHTER_HEIGHT // 2
        
        # 使用回合数作为"层数"（影响敌人强度）
        enemy = Enemy(x, y, enemy_type, round_num)
        enemy.set_target(self.player)

        # 视觉统一：把 P2（敌人）外观渲染成 BOSS
        enemy.sprite_key = EnemyType.BOSS
        # 初始化敌人动画（若存在 assets/images/enemies/boss/ 帧图则启用）
        enemy.init_animator(game_fps=FPS)
        
        return enemy
    
    def process_player_attack(self, attack: Attack):
        """处理玩家攻击"""
        if not attack.is_active():
            return
        
        attack_rect = attack.get_rect()
        damage = attack.damage
        
        # 应用连击伤害加成
        if self.combo_system.is_active():
            damage_multiplier = self.combo_system.get_damage_multiplier()
            damage = int(damage * damage_multiplier)
        
        # 检查暴击
        is_crit = random.random() < self.crit_chance
        if is_crit:
            damage = int(damage * 2)  # 暴击伤害×2
        
        # 检查命中敌人
        for enemy in self.enemies[:]:
            if enemy.health > 0 and not attack.check_hit(enemy.player_id):
                if attack_rect.colliderect(enemy.get_rect()):
                    # 计算击退力度
                    knockback = 2 if attack.attack_type == "heavy" else 1
                    
                    if enemy.take_damage(damage, attack.facing, knockback):
                        # 敌人死亡
                        self._on_enemy_death(enemy)
                    
                    attack.mark_hit(enemy.player_id)
                    
                    # 命中特效（火花+飘字+震动）
                    heavy = attack.attack_type in ["heavy", "skill2"]
                    self.effects.trigger_hit(
                        enemy.x,
                        enemy.y - int(FIGHTER_HEIGHT * FIGHTER_RENDER_SCALE) // 4,
                        damage,
                        crit=is_crit,
                        heavy=heavy,
                        color=(255, 255, 255),
                    )
                    self.audio_events.append(("hit", {"crit": is_crit, "heavy": heavy}))
                    
                    # 添加到连击系统
                    self.combo_system.add_hit(attack.attack_type, self.frame_count)
    
    def _on_enemy_death(self, enemy: Enemy):
        """敌人死亡处理"""
        # 移除敌人
        if enemy in self.enemies:
            self.enemies.remove(enemy)
        
        # 获得经验和金币
        if enemy.enemy_type == EnemyType.BOSS:
            exp = EXP_PER_BOSS
            gold = GOLD_PER_ENEMY * 10
        elif enemy.enemy_type == EnemyType.ELITE:
            exp = EXP_PER_ELITE
            gold = GOLD_PER_ENEMY * 3
        else:
            exp = EXP_PER_ENEMY
            gold = GOLD_PER_ENEMY
        
        self.player.add_exp(exp)
        self.player.add_gold(gold)
        
        # 更新统计
        self.kills += 1
        self.score += 100 * self.round
        
        # 生成掉落物
        self.drop_system.generate_drops(enemy.x, enemy.y, enemy.enemy_type, self.round)
        
        # 标记等待下一轮
        self.waiting_for_next_round = True
        self.round_end_timer = 120  # 2秒延迟，显示胜利提示
        self.audio_events.append(("enemy_down", {}))
    
    def process_enemy_attack(self, enemy: Enemy):
        """处理敌人攻击"""
        if enemy.health <= 0:
            return
        
        # 检查敌人攻击命中玩家
        attack_rect = enemy.get_attack_rect()
        if attack_rect and attack_rect.colliderect(self.player.get_rect()):
            if enemy.can_attack(self.player):
                damage = enemy.get_attack_damage()
                if self.player.take_damage(damage, enemy.facing):
                    # 玩家死亡
                    pass
                else:
                    # 玩家受击，中断连击
                    self.combo_system.reset()
                
                # 受击特效（火花+飘字+轻震动）
                self.effects.trigger_hit(
                    self.player.x,
                    self.player.y - int(FIGHTER_HEIGHT * FIGHTER_RENDER_SCALE) // 4,
                    damage,
                    crit=False,
                    heavy=damage >= 25,
                    color=(255, 120, 120),
                )
                self.audio_events.append(("player_hit", {}))
    
    def process_bullets(self):
        """处理子弹"""
        for bullet in self.bullets[:]:
            bullet.update()
            
            if bullet.is_off_screen():
                self.bullets.remove(bullet)
                continue
            
            bullet_rect = bullet.get_rect()
            
            if bullet.owner_id == 0:  # 玩家子弹
                # 检查命中敌人
                for enemy in self.enemies[:]:
                    if enemy.health > 0 and bullet_rect.colliderect(enemy.get_rect()):
                        damage = RANGED_ATTACK_DAMAGE
                        # 应用连击加成
                        if self.combo_system.is_active():
                            damage = int(damage * self.combo_system.get_damage_multiplier())
                        
                        if enemy.take_damage(damage):
                            self._on_enemy_death(enemy)
                        
                        self.effects.trigger_hit(
                            enemy.x,
                            enemy.y - int(FIGHTER_HEIGHT * FIGHTER_RENDER_SCALE) // 4,
                            damage,
                            crit=False,
                            heavy=False,
                            color=(200, 220, 255),
                        )
                        self.audio_events.append(("hit", {"crit": False, "heavy": False}))
                        
                        self.bullets.remove(bullet)
                        self.combo_system.add_hit("light", self.frame_count)
                        break
            
            else:  # 敌人子弹
                # 检查命中玩家
                if bullet_rect.colliderect(self.player.get_rect()):
                    damage = 10
                    if self.player.take_damage(damage):
                        # 玩家死亡
                        pass
                    else:
                        self.combo_system.reset()
                    
                    self.effects.trigger_hit(
                        self.player.x,
                        self.player.y - int(FIGHTER_HEIGHT * FIGHTER_RENDER_SCALE) // 4,
                        damage,
                        crit=False,
                        heavy=False,
                        color=(255, 120, 120),
                    )
                    self.audio_events.append(("player_hit", {}))
                    
                    self.bullets.remove(bullet)
    
    def update(self):
        """更新游戏世界"""
        self.frame_count += 1
        
        # 更新特效
        self.effects.update()
        
        # 更新玩家
        self.player.update()
        
        # 更新连击系统
        self.combo_system.update(self.frame_count)
        
        # 连击MP恢复
        if self.combo_system.is_active():
            mp_recover = self.combo_system.get_mp_recover()
            self.player.recover_mp(mp_recover)
        
        # 更新敌人
        for enemy in self.enemies[:]:
            enemy.update()
            
            # 处理敌人攻击
            self.process_enemy_attack(enemy)
            
            # 处理敌人远程出手（动画出手帧触发）
            bullet = enemy.pop_ranged_bullet()
            if bullet:
                self.bullets.append(bullet)
        
        # 更新攻击
        for attack in self.attacks[:]:
            attack.update()
            if not attack.is_active():
                self.attacks.remove(attack)
            else:
                # 处理玩家攻击
                self.process_player_attack(attack)
        
        # 处理子弹
        self.process_bullets()
        
        # 更新掉落系统（需要在主程序中传入equipment_manager）
        # self.drop_system.update(self.player.x, self.player.y, self.player)
        
        # 处理下一轮战斗
        if self.waiting_for_next_round:
            if self.round_end_timer > 0:
                self.round_end_timer -= 1
            else:
                # 重置玩家状态并开始下一轮
                self._reset_player_for_next_round()
                self.round += 1
                self._spawn_enemy_for_round()
                self.waiting_for_next_round = False
                self.audio_events.append(("round_win", {}))
    
    def _reset_player_for_next_round(self):
        """重置玩家状态（恢复HP/MP，重置位置）"""
        # 恢复HP和MP
        self.player.health = self.player.max_health
        self.player.mp = self.player.max_mp
        
        # 重置位置到左侧
        self.player.x = SCREEN_WIDTH // 4
        self.player.y = GROUND_Y - FIGHTER_HEIGHT // 2
        
        # 重置状态
        from engine.fighter import FighterState
        self.player.state = FighterState.IDLE
        self.player.velocity_x = 0
        self.player.velocity_y = 0
        self.player.on_ground = True
        
        # 重置连击
        self.combo_system.reset()
        
        # 清除所有攻击和子弹
        self.attacks.clear()
        self.bullets.clear()
        self.effects.clear()
    
    def add_attack(self, attack: Attack):
        """添加攻击"""
        self.attacks.append(attack)
    
    def add_bullet(self, bullet: Bullet):
        """添加子弹"""
        self.bullets.append(bullet)
    
    def get_game_state(self) -> dict:
        """获取游戏状态"""
        return {
            "round": self.round,
            "score": self.score,
            "kills": self.kills,
            "combo": self.combo_system.get_combo_count(),
            "max_combo": self.combo_system.get_max_combo()
        }

