"""
格斗游戏AI控制器
"""
import random
import math
from typing import Optional
from engine.fighter import Fighter, FighterState
from engine.config import *


class FightingAIController:
    """格斗游戏AI控制器类"""
    
    def __init__(self, ai_fighter: Fighter, player_fighter: Fighter):
        """
        初始化AI控制器
        :param ai_fighter: AI控制的角色
        :param player_fighter: 玩家角色
        """
        self.ai_fighter = ai_fighter
        self.player_fighter = player_fighter
        
        # AI状态
        self.state = "idle"  # idle, approach, attack, defend, retreat
        self.state_timer = 0
        self.decision_timer = 0
        
        # 攻击决策
        self.last_attack_time = 0
        self.attack_cooldown = 0
        
        # 防御决策
        self.defend_timer = 0
        
    def update(self) -> dict:
        """
        更新AI行为
        :return: 输入字典
        """
        if self.ai_fighter.health <= 0:
            return self._get_empty_input()
        
        # 计算到玩家的距离和方向
        dx = self.player_fighter.x - self.ai_fighter.x
        distance = abs(dx)
        
        # 更新状态计时器
        self.state_timer += 1
        self.decision_timer += 1
        self.attack_cooldown = max(0, self.attack_cooldown - 1)
        
        # 每30帧重新决策
        if self.decision_timer >= 30:
            self.decision_timer = 0
            self._make_decision(distance, dx)
        
        # 执行当前状态的行为
        inputs = self._execute_behavior(distance, dx)
        
        return inputs
    
    def _make_decision(self, distance: float, dx: float):
        """做出决策"""
        # 如果生命值低于30%，更倾向于防御和撤退
        if self.ai_fighter.health < self.ai_fighter.max_health * 0.3:
            if random.random() < 0.4:
                self.state = "defend"
                self.state_timer = 0
                return
        
        # 如果玩家正在攻击，优先防御
        if self.player_fighter.state in [FighterState.ATTACKING_LIGHT, 
                                         FighterState.ATTACKING_HEAVY,
                                         FighterState.SKILL1, FighterState.SKILL2]:
            if distance < ATTACK_RANGE + 50:
                if random.random() < 0.7:
                    self.state = "defend"
                    self.state_timer = 0
                    return
        
        # 根据距离决定行为
        if distance > ATTACK_RANGE + 100:
            # 距离较远，接近
            self.state = "approach"
        elif distance < ATTACK_RANGE:
            # 在攻击范围内
            if self.ai_fighter.energy >= SKILL2_ENERGY_COST and random.random() < 0.3:
                self.state = "skill2"
            elif self.ai_fighter.energy >= SKILL1_ENERGY_COST and random.random() < 0.5:
                self.state = "skill1"
            elif random.random() < 0.6:
                self.state = "attack"
            else:
                self.state = "defend"
        else:
            # 中等距离
            if random.random() < 0.5:
                self.state = "approach"
            else:
                self.state = "attack"
    
    def _execute_behavior(self, distance: float, dx: float) -> dict:
        """执行行为"""
        inputs = self._get_empty_input()
        
        if self.state == "approach":
            # 接近玩家
            if dx > 0:
                inputs["move_right"] = True
            else:
                inputs["move_left"] = True
            
            # 随机跳跃
            if random.random() < 0.1 and self.ai_fighter.on_ground:
                inputs["jump"] = True
        
        elif self.state == "attack":
            # 攻击
            if self.ai_fighter.attack_cooldown <= 0:
                if random.random() < 0.6:
                    inputs["light_attack"] = True
                else:
                    inputs["heavy_attack"] = True
                self.attack_cooldown = 30
        
        elif self.state == "defend":
            # 防御
            inputs["defend"] = True
            
            # 防御时可能后退
            if self.ai_fighter.health < self.ai_fighter.max_health * 0.5:
                if dx > 0:
                    inputs["move_left"] = True
                else:
                    inputs["move_right"] = True
        
        elif self.state == "skill1":
            # 使用技能1
            if self.ai_fighter.energy >= SKILL1_ENERGY_COST and self.ai_fighter.attack_cooldown <= 0:
                inputs["skill1"] = True
                self.attack_cooldown = 60
        
        elif self.state == "skill2":
            # 使用技能2
            if self.ai_fighter.energy >= SKILL2_ENERGY_COST and self.ai_fighter.attack_cooldown <= 0:
                inputs["skill2"] = True
                self.attack_cooldown = 120
        
        elif self.state == "retreat":
            # 撤退
            if dx > 0:
                inputs["move_left"] = True
            else:
                inputs["move_right"] = True
            
            # 撤退时可能跳跃
            if random.random() < 0.2 and self.ai_fighter.on_ground:
                inputs["jump"] = True
        
        # 确保面向玩家
        if dx > 0 and self.ai_fighter.facing < 0:
            inputs["move_right"] = True
        elif dx < 0 and self.ai_fighter.facing > 0:
            inputs["move_left"] = True
        
        return inputs
    
    def _get_empty_input(self) -> dict:
        """获取空输入"""
        return {
            "move_left": False,
            "move_right": False,
            "jump": False,
            "crouch": False,
            "light_attack": False,
            "heavy_attack": False,
            "defend": False,
            "skill1": False,
            "skill2": False
        }

