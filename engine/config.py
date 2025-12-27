"""
游戏配置常量
"""
import pygame

# 屏幕配置
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
BROWN = (139, 69, 19)
DARK_GREEN = (0, 100, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)

# 玩家颜色（最多4人）
PLAYER_COLORS = [
    BLUE,      # 玩家1 - 蓝色
    RED,       # 玩家2 - 红色
    GREEN,     # 玩家3 - 绿色
    YELLOW     # 玩家4 - 黄色
]

# 坦克配置
TANK_SIZE = 40
TANK_SPEED = 4
BULLET_SPEED = 10
BULLET_SIZE = 6
TANK_MAX_HEALTH = 3
TANK_RELOAD_DELAY = 30  # 帧数

# 网络配置
NETWORK_PORT = 8888
NETWORK_BROADCAST_PORT = 8889  # UDP广播端口
NETWORK_BROADCAST_INTERVAL = 2.0  # 广播间隔（秒）
NETWORK_DISCOVERY_TIMEOUT = 3.0  # 发现超时（秒）
NETWORK_BUFFER_SIZE = 4096
NETWORK_TIMEOUT = 5.0
NETWORK_TICK_RATE = 20  # 每秒发送20次状态更新

# 游戏规则
MAX_PLAYERS = 4
RESPAWN_TIME = 180  # 重生时间（帧数）
GAME_DURATION = 300  # 游戏时长（秒）

# 格斗游戏配置
MAX_FIGHTING_PLAYERS = 2  # 格斗游戏最大玩家数（严格限制为2人）
FIGHTER_WIDTH = 60  # 角色宽度
FIGHTER_HEIGHT = 80  # 角色高度
FIGHTER_RENDER_SCALE = 3  # 角色渲染缩放（仅视觉，不影响碰撞/物理）
FIGHTER_SPEED = 5  # 移动速度（像素/帧）
FIGHTER_JUMP_POWER = 12  # 跳跃力度
FIGHTER_GRAVITY = 0.6  # 重力加速度
FIGHTER_MAX_HEALTH = 100  # 最大生命值
FIGHTER_MAX_ENERGY = 100  # 最大能量值

# 攻击配置
LIGHT_ATTACK_DAMAGE = 10  # 轻攻击伤害
HEAVY_ATTACK_DAMAGE = 20  # 重攻击伤害
SKILL1_DAMAGE = 30  # 技能1伤害
SKILL2_DAMAGE = 50  # 技能2伤害
RANGED_ATTACK_DAMAGE = 12  # 远程攻击伤害（L键）
ATTACK_RANGE = 80  # 攻击范围（像素）
LIGHT_ATTACK_COOLDOWN = 15  # 轻攻击冷却（帧数）
HEAVY_ATTACK_COOLDOWN = 30  # 重攻击冷却（帧数）
SKILL1_COOLDOWN = 60  # 技能1冷却（帧数）
SKILL2_COOLDOWN = 120  # 技能2冷却（帧数）
RANGED_ATTACK_COOLDOWN = 18  # 远程攻击冷却（帧数）

# 调试开关：是否显示攻击判定框（红/黄矩形）
DEBUG_SHOW_ATTACK_HITBOX = False

# 调试开关：是否显示角色状态遮罩（受击红/攻击黄的大色块）
DEBUG_SHOW_STATE_OVERLAY = False

# 防御配置
DEFENSE_DAMAGE_REDUCTION = 0.5  # 防御时伤害减少50%
DEFENSE_BAR_MAX = 100  # 防御条最大值
DEFENSE_DRAIN_RATE = 2  # 防御时防御条消耗速度（每帧）
DEFENSE_RECOVER_RATE = 0.5  # 防御条恢复速度（每帧）

# 能量系统
ENERGY_GAIN_ON_HIT = 5  # 被攻击时获得能量
ENERGY_GAIN_ON_ATTACK = 3  # 攻击时获得能量
SKILL1_ENERGY_COST = 30  # 技能1消耗能量
SKILL2_ENERGY_COST = 50  # 技能2消耗能量

# 格斗游戏规则
FIGHTING_GAME_DURATION = 99  # 游戏时长（秒）
GROUND_Y = SCREEN_HEIGHT - 100  # 地面Y坐标

# ========== DNF风格Roguelike配置 ==========

# MP系统配置
PLAYER_MAX_MP = 100  # 玩家最大MP
MP_RECOVER_RATE = 0.5  # MP恢复速度（每帧）
MP_RECOVER_ON_COMBO = 2  # 连击时MP恢复（每连击）

# 属性系统
BASE_STRENGTH = 10  # 基础力量
BASE_INTELLIGENCE = 10  # 基础智力
BASE_VITALITY = 10  # 基础体力
BASE_SPIRIT = 10  # 基础精神
STRENGTH_TO_ATTACK = 2  # 力量转换为攻击力的倍率
INTELLIGENCE_TO_MAGIC = 2  # 智力转换为魔法攻击的倍率
VITALITY_TO_HP = 10  # 体力转换为HP的倍率
SPIRIT_TO_MP = 5  # 精神转换为MP的倍率

# 等级系统
BASE_EXP_REQUIRED = 100  # 基础升级所需经验
EXP_GROWTH_RATE = 1.5  # 经验增长倍率
EXP_PER_ENEMY = 10  # 每个敌人提供的经验
EXP_PER_ELITE = 30  # 精英敌人提供的经验
EXP_PER_BOSS = 100  # Boss提供的经验
STAT_POINTS_PER_LEVEL = 5  # 每级获得的属性点
SKILL_POINTS_PER_LEVEL = 1  # 每级获得的技能点

# 连招系统配置
COMBO_TIMEOUT = 180  # 连击超时时间（帧数，3秒）
COMBO_DAMAGE_BONUS_PER_HIT = 0.05  # 每连击伤害加成（5%）
MAX_COMBO_DAMAGE_BONUS = 2.0  # 最大连击伤害加成（200%）
COMBO_MP_RECOVER = 1  # 连击时MP恢复量

# 技能系统配置
SKILL_BASE_MP_COST = 20  # 基础技能MP消耗
SKILL_COOLDOWN_BASE = 60  # 基础技能冷却（帧数）
SKILL_LEVEL_MAX = 10  # 技能最大等级
SKILL_DAMAGE_PER_LEVEL = 0.1  # 每级技能伤害提升（10%）
SKILL_COOLDOWN_REDUCTION_PER_LEVEL = 0.05  # 每级冷却减少（5%）

# 职业配置
CLASSES = {
    "swordsman": {  # 剑士
        "name": "剑士",
        "base_str": 15,
        "base_int": 5,
        "base_vit": 12,
        "base_spr": 8,
        "color": BLUE,
        "attack_type": "physical"
    },
    "mage": {  # 法师
        "name": "法师",
        "base_str": 5,
        "base_int": 15,
        "base_vit": 8,
        "base_spr": 12,
        "color": PURPLE,
        "attack_type": "magic"
    },
    "fighter": {  # 格斗家
        "name": "格斗家",
        "base_str": 12,
        "base_int": 8,
        "base_vit": 15,
        "base_spr": 5,
        "color": RED,
        "attack_type": "physical"
    },
    "gunner": {  # 枪手
        "name": "枪手",
        "base_str": 8,
        "base_int": 12,
        "base_vit": 10,
        "base_spr": 10,
        "color": YELLOW,
        "attack_type": "physical"
    }
}

# 房间/副本配置
ROOM_WIDTH = SCREEN_WIDTH
ROOM_HEIGHT = SCREEN_HEIGHT
ROOMS_PER_FLOOR = 5  # 每层房间数
BOSS_ROOM_INTERVAL = 5  # 每N个房间一个Boss
ELITE_ROOM_CHANCE = 0.2  # 精英房间概率
SHOP_ROOM_CHANCE = 0.1  # 商店房间概率
TREASURE_ROOM_CHANCE = 0.05  # 宝箱房间概率
REST_ROOM_CHANCE = 0.1  # 休息房间概率

# 敌人配置
ENEMY_BASE_HEALTH = 50  # 敌人基础生命值
ENEMY_HEALTH_GROWTH = 1.2  # 敌人生命值增长倍率（每层）
ENEMY_BASE_DAMAGE = 10  # 敌人基础伤害
ENEMY_DAMAGE_GROWTH = 1.15  # 敌人伤害增长倍率（每层）

# 掉落系统配置
DROP_CHANCE_EQUIPMENT = 0.1  # 装备掉落概率
DROP_CHANCE_CONSUMABLE = 0.3  # 消耗品掉落概率
DROP_CHANCE_MATERIAL = 0.5  # 材料掉落概率
DROP_CHANCE_GOLD = 1.0  # 金币掉落概率（必定）
GOLD_PER_ENEMY = 10  # 每个敌人掉落金币数

# 装备稀有度颜色
RARITY_COLORS = {
    "common": WHITE,      # 普通 - 白色
    "uncommon": GREEN,    # 高级 - 绿色
    "rare": BLUE,         # 稀有 - 蓝色
    "epic": PURPLE,       # 史诗 - 紫色
    "legendary": ORANGE   # 传说 - 橙色
}

