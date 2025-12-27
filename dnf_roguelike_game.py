"""
DNF风格横版动作Roguelike游戏 - 主程序
"""
import pygame
import sys
from typing import Optional
from engine.config import *
from engine.player import Player
from engine.combo import ComboSystem
from engine.skill import SkillTree
from engine.fighter import FighterState
from engine.attack import Attack
from engine.bullet import Bullet
from engine.dnf_world import DNFWorld
from engine.drop import DropSystem
from engine.equipment import EquipmentManager
from ui.dnf_hud import DNFHUD
from ui.upgrade_menu import UpgradeMenu
from ui.skill_tree import SkillTreeUI
from ui.inventory import InventoryUI
from engine.audio import AudioManager


class DNFGame:
    """DNF风格Roguelike游戏主类"""
    
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("DNF风格横版动作Roguelike")
        self.clock = pygame.time.Clock()
        
        # 音频
        self.audio = AudioManager()
        self.audio.init()
        self._last_state = None
        
        # 游戏状态
        self.state = "menu"  # menu, character_select, game, pause, game_over
        
        # 玩家
        self.player: Optional[Player] = None
        self.player_class: Optional[str] = None
        self.skill_tree: Optional[SkillTree] = None
        self.equipment_manager: Optional[EquipmentManager] = None
        
        # 游戏世界
        self.world: Optional[DNFWorld] = None
        self.drop_system = DropSystem()
        
        # UI
        self.hud = DNFHUD(self.screen)
        self.upgrade_menu = UpgradeMenu(self.screen)
        self.skill_tree_ui = SkillTreeUI(self.screen)
        self.inventory_ui = InventoryUI(self.screen)
        self.showing_upgrade = False
        self.pending_upgrades: list = []
        
        # 输入状态
        self.input_state = {
            "move_left": False,
            "move_right": False,
            "jump": False,
            "light_attack": False,
            "heavy_attack": False,
            # 仅保留三种攻击：J/K/L（L 为远程，使用轮询+冷却，不走 input_state）
        }
        
        # 远程攻击冷却（L键）
        self.ranged_cooldown = 0
        
        self.running = True
    
    def start_new_game(self, class_name: str):
        """开始新游戏"""
        self.player_class = class_name
        self.player = Player(SCREEN_WIDTH // 4, GROUND_Y - FIGHTER_HEIGHT // 2, class_name)
        self.skill_tree = SkillTree(class_name)
        self.equipment_manager = EquipmentManager(self.player)
        
        # 创建游戏世界
        self.world = DNFWorld(self.player)
        self.world.start_battle()  # 开始对战模式
        
        # 切换到战斗BGM
        self.audio.play_music("battle", loop=True)
        
        self.drop_system.clear()
        self.showing_upgrade = False
        self.pending_upgrades = []
        
        self.state = "game"
    
    def handle_events(self):
        """处理事件"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                # 全局音量/静音快捷键
                if event.key == pygame.K_m:
                    self.audio.toggle_mute()
                elif event.key == pygame.K_EQUALS or event.key == pygame.K_PLUS:
                    self.audio.change_music_volume(+0.05)
                elif event.key == pygame.K_MINUS:
                    self.audio.change_music_volume(-0.05)
                if self.state == "menu":
                    if event.key == pygame.K_SPACE:
                        self.state = "character_select"
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
                
                elif self.state == "character_select":
                    if event.key == pygame.K_1:
                        self.start_new_game("swordsman")
                    elif event.key == pygame.K_2:
                        self.start_new_game("mage")
                    elif event.key == pygame.K_3:
                        self.start_new_game("fighter")
                    elif event.key == pygame.K_4:
                        self.start_new_game("gunner")
                    elif event.key == pygame.K_ESCAPE:
                        self.state = "menu"
                
                elif self.state == "game":
                    if self.showing_upgrade:
                        # 升级选择界面
                        selected = self.upgrade_menu.handle_input(event.key)
                        if selected is not None and selected < len(self.pending_upgrades):
                            self.pending_upgrades[selected].apply(self.player)
                            self.showing_upgrade = False
                            self.pending_upgrades = []
                    elif self.skill_tree_ui.visible:
                        # 技能树界面
                        if self.skill_tree_ui.handle_input(event.key, self.skill_tree):
                            pass  # 界面已关闭
                    elif self.inventory_ui.visible:
                        # 背包界面
                        self.inventory_ui.handle_input(event.key, self.equipment_manager)
                    else:
                        if event.key == pygame.K_w or event.key == pygame.K_UP:
                            self.input_state["jump"] = True
                        elif event.key == pygame.K_j:
                            # 职业限制：
                            # - swordsman: J 轻击
                            # - fighter:   J 轻击
                            if self.player_class in ["swordsman", "fighter"]:
                                self.input_state["light_attack"] = True
                        elif event.key == pygame.K_t:
                            # 打开/关闭技能树
                            self.skill_tree_ui.toggle()
                        elif event.key == pygame.K_b:
                            # 打开/关闭背包
                            self.inventory_ui.toggle()
                        elif event.key == pygame.K_k:
                            # 职业限制：剑士仅重击
                            if self.player_class in ["swordsman"]:
                                self.input_state["heavy_attack"] = True
                        elif event.key == pygame.K_l:
                            # 职业限制：法师/枪手 仅远程（按下立即射一次）
                            # 剑士：远程攻击走动画同步（按下立即触发一次）
                            if self.player_class in ["mage", "gunner"]:
                                self._try_fire_ranged()
                            elif self.player_class == "swordsman":
                                self._try_fire_ranged()
                        elif event.key == pygame.K_ESCAPE:
                            self.state = "pause"
                
                elif self.state == "pause":
                    if event.key == pygame.K_ESCAPE:
                        self.state = "game"
                    elif event.key == pygame.K_q:
                        self.state = "menu"
                
                elif self.state == "game_over":
                    if event.key == pygame.K_SPACE:
                        self.state = "menu"
                    elif event.key == pygame.K_ESCAPE:
                        self.running = False
            
            elif event.type == pygame.KEYUP:
                if self.state == "game":
                    # 移动/防御使用 key.get_pressed() 轮询，避免漏掉 KEYUP 导致“卡住”
                    pass
    
    def update(self):
        """更新游戏状态"""
        if self.state == "game" and self.player and self.world:
            if self.showing_upgrade or self.skill_tree_ui.visible or self.inventory_ui.visible:
                # UI界面打开时，不更新游戏（但可以处理UI输入）
                return
            
            # 彻底改善移动：每帧轮询按键，直接设置速度，避免 KEYUP 丢失/状态机锁死
            keys = pygame.key.get_pressed()
            move_left = keys[pygame.K_a] or keys[pygame.K_LEFT]
            move_right = keys[pygame.K_d] or keys[pygame.K_RIGHT]
            ranged = keys[pygame.K_l]  # L键：远程攻击（按住连射）
            
            desired_dir = (1 if move_right else 0) + (-1 if move_left else 0)
            
            if self.player.hit_stun > 0:
                # 受击硬直期间保持击退/物理效果，不用输入覆盖速度
                pass
            else:
                if desired_dir == 0:
                    self.player.stop_moving()
                else:
                    # 直接写速度，确保“必定能动”
                    self.player.velocity_x = desired_dir * float(getattr(self.player, "speed", FIGHTER_SPEED))
                    self.player.facing = 1 if desired_dir > 0 else -1
                    # 仅用于表现：在空闲/防御时切换到移动状态
                    if self.player.state in [FighterState.IDLE, FighterState.DEFENDING]:
                        self.player.state = FighterState.MOVING
            
            if self.input_state["jump"]:
                self.player.jump()
            
            if self.input_state["light_attack"]:
                if self.player.light_attack():
                    # swordsman：动画出手帧同步（有对应 light 帧才延迟，否则立刻生效）
                    if (
                        self.player_class == "swordsman"
                        and getattr(self.player, "animator", None) is not None
                        and self.player.animator.has_clip("light")
                    ):
                        self.player.pending_attack = {
                            "kind": "melee",
                            "type": "light",
                            "damage": self.player.get_attack_damage(),
                        }
                    else:
                        attack = Attack(
                            self.player.player_id,
                            "light",
                            self.player.x,
                            self.player.y,
                            self.player.facing,
                            self.player.get_attack_damage()
                        )
                        self.world.add_attack(attack)
            
            if self.input_state["heavy_attack"]:
                if self.player.heavy_attack():
                    # 动画出手帧同步（仅 swordsman 测试：有 animator 才延迟，否则立刻生效）
                    if (
                        self.player_class == "swordsman"
                        and getattr(self.player, "animator", None) is not None
                        and self.player.animator.has_clip("heavy")
                    ):
                        self.player.pending_attack = {
                            "kind": "melee",
                            "type": "heavy",
                            "damage": self.player.get_attack_damage(),
                        }
                    else:
                        attack = Attack(
                            self.player.player_id,
                            "heavy",
                            self.player.x,
                            self.player.y,
                            self.player.facing,
                            self.player.get_attack_damage()
                        )
                        self.world.add_attack(attack)
            
            # swordsman：动画到达出手帧才真正生成 Attack/子弹
            if self.player_class == "swordsman" and getattr(self.player, "animator", None) is not None:
                if getattr(self.player, "pending_attack", None):
                    try:
                        if self.player.animator.pop_hit_event():
                            pa = self.player.pending_attack
                            kind = pa.get("kind", "melee")
                            if kind == "melee":
                                attack = Attack(
                                    self.player.player_id,
                                    pa.get("type", "heavy"),
                                    self.player.x,
                                    self.player.y,
                                    self.player.facing,
                                    int(pa.get("damage", self.player.get_attack_damage()))
                                )
                                self.world.add_attack(attack)
                            elif kind == "ranged":
                                # 远程：参考法师子弹模式
                                self._spawn_ranged_bullet()
                            self.player.pending_attack = None
                    except Exception:
                        # 出现异常则回退为立即生效，避免卡死
                        self.player.pending_attack = None
            
            # 远程攻击（L）：轮询 + 冷却（仅法师/枪手）
            if self.ranged_cooldown > 0:
                self.ranged_cooldown -= 1
            if ranged:
                if self.player_class in ["mage", "gunner"]:
                    self._try_fire_ranged()
                elif self.player_class == "swordsman":
                    self._try_fire_ranged()
            
            # 更新游戏世界
            self.world.update()
            
            # 消费音效事件
            if hasattr(self.world, "audio_events") and self.world.audio_events:
                for name, _payload in self.world.audio_events:
                    # 目前先用固定映射，后续可按 payload 做不同音色
                    if name in ["hit", "player_hit", "enemy_down", "round_win"]:
                        self.audio.play_sfx(name)
                self.world.audio_events.clear()
            
            # 更新掉落系统（需要equipment_manager）
            self.world.drop_system.update(self.player.x, self.player.y, 
                                        self.player, self.equipment_manager)
            
            # 同步掉落系统（从世界获取）
            self.drop_system = self.world.drop_system
            
            # 检查玩家死亡
            if self.player.health <= 0:
                self.state = "game_over"
            
            # 重置单次触发的输入
            self.input_state["jump"] = False
            self.input_state["light_attack"] = False
            self.input_state["heavy_attack"] = False
    
    def draw(self):
        """绘制"""
        # 状态切换时的BGM（menu）
        if self._last_state != self.state:
            self._last_state = self.state
            if self.state in ["menu", "character_select"]:
                self.audio.play_music("menu", loop=True)
            elif self.state in ["game"]:
                self.audio.play_music("battle", loop=True)

        # 背景：优先用背景图，否则回退纯色
        if not hasattr(self, "_bg_surface"):
            self._bg_surface = None
            try:
                import os
                bg_path = os.path.join(
                    os.path.dirname(__file__),
                    "assets",
                    "images",
                    "backgrounds",
                    "battle.png",
                )
                if os.path.exists(bg_path):
                    img = pygame.image.load(bg_path).convert()
                    self._bg_surface = pygame.transform.smoothscale(img, (SCREEN_WIDTH, SCREEN_HEIGHT))
            except Exception:
                self._bg_surface = None

        if self._bg_surface is not None:
            self.screen.blit(self._bg_surface, (0, 0))
        else:
            self.screen.fill((20, 20, 40))
        
        if self.state == "menu":
            self._draw_menu()
        elif self.state == "character_select":
            self._draw_character_select()
        elif self.state == "game":
            # 先绘制游戏画面
            self._draw_game()
            
            # 绘制UI界面（如果有打开）
            if self.showing_upgrade:
                self.upgrade_menu.draw(self.pending_upgrades)
            elif self.skill_tree_ui.visible:
                self.skill_tree_ui.draw(self.skill_tree, self.player)
            elif self.inventory_ui.visible:
                self.inventory_ui.draw(self.equipment_manager)
        elif self.state == "pause":
            self._draw_pause()
        elif self.state == "game_over":
            self._draw_game_over()
        
        pygame.display.flip()

    def _try_fire_ranged(self):
        """尝试发射远程攻击（L键）"""
        if not self.player or not self.world:
            return
        if self.player.hit_stun > 0:
            return
        if self.ranged_cooldown > 0:
            return

        # swordsman：如果有 ranged 动画帧，则延迟到出手帧再真正发射
        if (
            self.player_class == "swordsman"
            and getattr(self.player, "animator", None) is not None
            and self.player.animator.has_clip("ranged")
        ):
            # 启动动画（hit_frame 在 fighter.py 中设定）
            # 这里只放入 pending，让 pop_hit_event 触发时再发射
            self.player.pending_attack = {"kind": "ranged", "type": "ranged"}
            # 播放 ranged 动画，并把出手帧设为 2（建议 2–3，这里取 2）
            try:
                from engine.animation import ClipSpec
                from engine.fighter import FighterState
                self.player.state = FighterState.SKILL1  # 复用状态，避免 idle/run 覆盖动画
                self.player.state_timer = max(10, RANGED_ATTACK_COOLDOWN)
                self.player.animator.play(ClipSpec(name="ranged", fps=12, loop=False, hit_frame=2), restart=True)
            except Exception:
                pass
            self.ranged_cooldown = RANGED_ATTACK_COOLDOWN
            return

        # 其他：立即发射
        self._spawn_ranged_bullet()
        self.ranged_cooldown = RANGED_ATTACK_COOLDOWN

    def _spawn_ranged_bullet(self):
        """实际生成远程子弹（参考法师模式）"""
        if not self.player or not self.world:
            return
        angle = 90 if self.player.facing > 0 else 270
        spawn_x = self.player.x + (int(FIGHTER_WIDTH * FIGHTER_RENDER_SCALE) // 2 + 12) * self.player.facing
        spawn_y = self.player.y
        b = Bullet(spawn_x, spawn_y, angle, self.player.player_id)
        b.color = CYAN
        self.world.add_bullet(b)
        self.audio.play_sfx("shoot")
    
    def _draw_menu(self):
        """绘制主菜单"""
        try:
            from ui.font_utils import get_font
            font = get_font(48)
            title = font.render("DNF风格横版动作Roguelike", True, WHITE)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 100))
            self.screen.blit(title, title_rect)
            
            font_small = get_font(24)
            hint = font_small.render("按空格键选择职业", True, GRAY)
            hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(hint, hint_rect)
        except:
            pass
    
    def _draw_character_select(self):
        """绘制职业选择界面"""
        try:
            from ui.font_utils import get_font
            font_title = get_font(36)
            font_item = get_font(24)
            
            title = font_title.render("选择职业", True, WHITE)
            title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 100))
            self.screen.blit(title, title_rect)
            
            classes = [
                ("1", "swordsman", "剑士", "近战高伤害"),
                ("2", "mage", "法师", "远程范围攻击"),
                ("3", "fighter", "格斗家", "快速连击"),
                ("4", "gunner", "枪手", "远程高射速")
            ]
            
            y_start = 200
            for i, (key, class_name, name, desc) in enumerate(classes):
                class_data = CLASSES.get(class_name, {})
                color = class_data.get("color", WHITE)
                
                text = font_item.render(f"{key}. {name} - {desc}", True, color)
                self.screen.blit(text, (SCREEN_WIDTH // 2 - 200, y_start + i * 60))
        except:
            pass
    
    def _draw_game(self):
        """绘制游戏画面"""
        if not self.world:
            return
        
        # 场景层：用于屏幕震动（HUD/菜单不震动）
        scene = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        
        # 绘制地面
        pygame.draw.line(scene, GRAY, (0, GROUND_Y), (SCREEN_WIDTH, GROUND_Y), 2)
        
        # 绘制玩家
        if self.player:
            self.player.draw(scene)
        
        # 绘制敌人
        for enemy in self.world.enemies:
            if enemy.health > 0:
                enemy.draw(scene)
        
        # 绘制攻击
        for attack in self.world.attacks:
            attack.draw(scene)
        
        # 绘制子弹
        for bullet in self.world.bullets:
            bullet.draw(scene)
        
        # 绘制掉落物
        self.drop_system.draw(scene)
        
        # 绘制特效（粒子/飘字）
        self.world.effects.draw(scene)
        
        # 应用屏幕震动
        offset_x, offset_y = self.world.effects.get_camera_offset()
        self.screen.blit(scene, (offset_x, offset_y))
        
        # HUD（显示回合数）—不震动（不再显示技能栏，避免与三种攻击键冲突）
        self.hud.draw(self.player, self.world.combo_system, None, self.world.round, None)
        
        # 如果正在等待下一轮，显示胜利提示（不震动）
        if self.world.waiting_for_next_round:
            try:
                from ui.font_utils import get_font
                font = get_font(48)
                victory_text = font.render(f"第 {self.world.round} 回合胜利！", True, YELLOW)
                text_rect = victory_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                self.screen.blit(victory_text, text_rect)
                
                font_small = get_font(24)
                next_text = font_small.render("准备下一轮战斗...", True, WHITE)
                next_rect = next_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
                self.screen.blit(next_text, next_rect)
            except:
                pass
    
    
    def _draw_pause(self):
        """绘制暂停菜单"""
        try:
            from ui.font_utils import get_font
            font = get_font(36)
            text = font.render("游戏暂停", True, WHITE)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
            self.screen.blit(text, text_rect)
            
            font_small = get_font(24)
            hint = font_small.render("ESC继续 | Q返回主菜单", True, GRAY)
            hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            self.screen.blit(hint, hint_rect)
        except:
            pass
    
    def _draw_game_over(self):
        """绘制游戏结束"""
        try:
            from ui.font_utils import get_font
            font = get_font(48)
            text = font.render("游戏结束", True, RED)
            text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(text, text_rect)
            
            font_small = get_font(24)
            if self.player and self.world:
                score_text = font_small.render(f"最终分数: {self.world.score}", True, WHITE)
                score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
                self.screen.blit(score_text, score_rect)
                
                level_text = font_small.render(f"达到等级: {self.player.level}", True, WHITE)
                level_rect = level_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
                self.screen.blit(level_text, level_rect)
                
                combo_text = font_small.render(f"最大连击: {self.world.combo_system.get_max_combo()}", True, WHITE)
                combo_rect = combo_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
                self.screen.blit(combo_text, combo_rect)
            
            hint = font_small.render("按空格键返回主菜单", True, GRAY)
            hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 120))
            self.screen.blit(hint, hint_rect)
        except:
            pass
    
    def run(self):
        """运行游戏"""
        while self.running:
            self.clock.tick(FPS)
            self.handle_events()
            self.update()
            self.draw()
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = DNFGame()
    game.run()

