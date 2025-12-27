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
ATTACK_RANGE = 80  # 攻击范围（像素）
LIGHT_ATTACK_COOLDOWN = 15  # 轻攻击冷却（帧数）
HEAVY_ATTACK_COOLDOWN = 30  # 重攻击冷却（帧数）
SKILL1_COOLDOWN = 60  # 技能1冷却（帧数）
SKILL2_COOLDOWN = 120  # 技能2冷却（帧数）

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

