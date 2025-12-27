"""
双人横版格斗游戏 - 主程序
"""
import pygame  # type: ignore
import sys
import socket
import threading
import time
from typing import Optional

from engine.config import *
from engine.fighting_world import FightingWorld
from network.server import GameServer
from network.client import GameClient
from network.protocol import create_game_end, create_fighting_input
from ui.menu import Menu
from ui.lobby import Lobby
from ui.fighting_hud import FightingHUD
from ui.ip_input import IPInput
from ai.fighting_ai_controller import FightingAIController


class FightingGameApp:
    """格斗游戏应用主类"""
    
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("双人横版格斗游戏")
        self.clock = pygame.time.Clock()
        
        # 游戏状态
        self.state = "menu"  # menu, ip_input, lobby, game, game_over
        
        # 游戏世界
        self.fighting_world = FightingWorld()
        
        # 网络
        self.server: Optional[GameServer] = None
        self.client: Optional[GameClient] = None
        self.is_host = False
        self.local_player_id = None
        
        # UI
        self.menu = Menu(self.screen)
        self.lobby: Optional[Lobby] = None
        self.hud: Optional[FightingHUD] = None
        self.ip_input: Optional[IPInput] = None
        
        # 输入状态
        self.input_state = {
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
        
        # AI控制器（单人模式）
        self.ai_controller: Optional[FightingAIController] = None
        
        self.running = True
    
    def run(self):
        """运行游戏主循环"""
        while self.running:
            self.clock.tick(FPS)
            
            # 处理事件
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.handle_event(event)
            
            # 更新
            self.update()
            
            # 绘制
            self.draw()
        
        self.cleanup()
        pygame.quit()
        sys.exit()
    
    def handle_event(self, event: pygame.event.Event):
        """处理事件"""
        if self.state == "menu":
            option = self.menu.handle_event(event)
            if option == "创建主机":
                self.start_host()
            elif option == "加入游戏":
                self.start_client()
            elif option == "单人游戏":
                self.start_single_player()
            elif option == "退出":
                self.running = False
        
        elif self.state == "ip_input":
            if hasattr(self, 'ip_input') and self.ip_input:
                input_result = self.ip_input.handle_event(event)
                if input_result == "cancel":
                    self.back_to_menu()
                elif input_result == "confirm":
                    host = self.ip_input.get_ip()
                    self.ip_input = None
                    
                    # 显示连接中提示
                    self.screen.fill((20, 20, 40))
                    from ui.font_utils import get_font
                    font = get_font(36)
                    connecting_text = font.render(f"正在连接到 {host}...", True, WHITE)
                    text_rect = connecting_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
                    self.screen.blit(connecting_text, text_rect)
                    pygame.display.flip()
                    
                    # 创建客户端
                    self.client = GameClient()
                    self.client.on_game_state_received = self.on_game_state_received
                    self.client.on_game_started = self.on_game_started
                    self.client.on_game_ended = self.on_game_ended
                    self.client.on_disconnected = self.on_disconnected
                    self.client.on_lobby_update = self.on_lobby_update
                    
                    if self.client.connect(host, NETWORK_PORT):
                        # 等待加入响应
                        start_time = time.time()
                        while time.time() - start_time < 2.0:
                            if self.client.player_id is not None:
                                self.local_player_id = self.client.player_id
                                self.lobby = Lobby(self.screen, is_host=False)
                                self.lobby.set_local_player_id(self.local_player_id)
                                self.state = "lobby"
                                break
                            elif not self.client.connected:
                                self._show_error_message(f"连接被拒绝\n服务器可能已满或已关闭")
                                self.client = None
                                return
                            time.sleep(0.1)
                        else:
                            if self.client.player_id is None:
                                self._show_error_message(f"连接超时\n请检查网络连接和主机IP地址")
                                self.client.disconnect()
                                self.client = None
                    else:
                        self._show_error_message(f"无法连接到 {host}\n请确保:\n1. 主机已启动游戏\n2. 在同一局域网\n3. IP地址正确")
                        self.client = None
        
        elif self.state == "lobby":
            if self.lobby:
                action = self.lobby.handle_event(event)
                if action == "ready":
                    ready = self.lobby.toggle_ready()
                    if self.client:
                        self.client.send_ready(ready)
                elif action == "start" and self.is_host:
                    # 检查是否满足开始条件（必须2人且都准备）
                    if self._can_start_game():
                        self.start_game()
                elif action == "back":
                    self.back_to_menu()
        
        elif self.state == "game":
            if event.type == pygame.KEYDOWN:
                # 移动
                if event.key == pygame.K_a or event.key == pygame.K_LEFT:
                    self.input_state["move_left"] = True
                elif event.key == pygame.K_d or event.key == pygame.K_RIGHT:
                    self.input_state["move_right"] = True
                # 跳跃
                elif event.key == pygame.K_w or event.key == pygame.K_UP:
                    self.input_state["jump"] = True
                # 下蹲
                elif event.key == pygame.K_s or event.key == pygame.K_DOWN:
                    self.input_state["crouch"] = True
                # 攻击
                elif event.key == pygame.K_j:
                    self.input_state["light_attack"] = True
                elif event.key == pygame.K_k:
                    self.input_state["heavy_attack"] = True
                # 防御
                elif event.key == pygame.K_l:
                    self.input_state["defend"] = True
                # 技能
                elif event.key == pygame.K_u:
                    self.input_state["skill1"] = True
                elif event.key == pygame.K_i:
                    self.input_state["skill2"] = True
                # 返回菜单
                elif event.key == pygame.K_ESCAPE:
                    self.back_to_menu()
            
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_a or event.key == pygame.K_LEFT:
                    self.input_state["move_left"] = False
                elif event.key == pygame.K_d or event.key == pygame.K_RIGHT:
                    self.input_state["move_right"] = False
                elif event.key == pygame.K_s or event.key == pygame.K_DOWN:
                    self.input_state["crouch"] = False
                elif event.key == pygame.K_l:
                    self.input_state["defend"] = False
        
        elif self.state == "game_over":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.back_to_menu()
    
    def update(self):
        """更新游戏状态"""
        if self.state == "game":
            # 处理输入
            if self.local_player_id is not None and self.local_player_id in self.fighting_world.fighters:
                # 单人模式：直接处理输入
                if self.ai_controller:
                    self.fighting_world.process_input(self.local_player_id, self.input_state)
                    
                    # 处理AI输入
                    ai_inputs = self.ai_controller.update()
                    self.fighting_world.process_input(1, ai_inputs)  # AI是玩家ID 1
                # 多人游戏模式：发送输入到服务器
                elif self.client and self.client.connected:
                    self.client.send_input(self.input_state)
                    
                    # 如果是主机，也需要处理本地输入
                    if self.is_host:
                        self.fighting_world.process_input(self.local_player_id, self.input_state)
                # 主机模式（无客户端连接）
                elif self.is_host and not self.client:
                    self.fighting_world.process_input(self.local_player_id, self.input_state)
            
            # 更新游戏世界（单人模式或主机模式）
            if self.ai_controller or self.is_host:
                self.fighting_world.update()
                
                # 检查游戏结束
                if self.fighting_world.game_over:
                    self.state = "game_over"
                    if self.server:
                        self.server.broadcast(create_game_end(self.fighting_world.winner_id))
            
            # 重置单次触发的输入
            self.input_state["jump"] = False
            self.input_state["light_attack"] = False
            self.input_state["heavy_attack"] = False
            self.input_state["skill1"] = False
            self.input_state["skill2"] = False
    
    def draw(self):
        """绘制"""
        if self.state == "menu":
            self.menu.draw()
        
        elif self.state == "ip_input":
            if hasattr(self, 'ip_input') and self.ip_input:
                self.ip_input.draw()
        
        elif self.state == "lobby":
            if self.lobby:
                self.lobby.draw()
        
        elif self.state == "game":
            # 绘制游戏世界
            self.fighting_world.draw(self.screen)
            
            # 绘制HUD
            if self.hud:
                self.hud.draw(
                    self.fighting_world.fighters,
                    self.fighting_world.game_over,
                    self.fighting_world.winner_id,
                    self.fighting_world.game_timer
                )
        
        elif self.state == "game_over":
            # 绘制游戏世界
            self.fighting_world.draw(self.screen)
            
            # 绘制HUD（包含游戏结束画面）
            if self.hud:
                self.hud.draw(
                    self.fighting_world.fighters,
                    True,
                    self.fighting_world.winner_id,
                    self.fighting_world.game_timer
                )
        
        pygame.display.flip()
    
    def start_host(self):
        """启动主机"""
        self.is_host = True
        self.local_player_id = 0
        
        # 创建服务器
        self.server = GameServer(
            game_world_callback=self.get_game_state,
            game_world_update_callback=self.process_player_inputs
        )
        self.server.start()
        
        # 添加本地玩家
        self.fighting_world.add_fighter(self.local_player_id)
        
        # 创建客户端连接到本地服务器（主机也作为客户端）
        self.client = GameClient()
        self.client.on_game_state_received = self.on_game_state_received
        self.client.on_game_started = self.on_game_started
        self.client.on_game_ended = self.on_game_ended
        self.client.on_disconnected = self.on_disconnected
        self.client.on_lobby_update = self.on_lobby_update
        
        # 连接到本地服务器
        if self.client.connect("localhost", NETWORK_PORT):
            start_time = time.time()
            while time.time() - start_time < 1.0:
                if self.client.player_id is not None:
                    self.local_player_id = self.client.player_id
                    break
                elif not self.client.connected:
                    print("警告: 主机客户端连接失败，使用默认玩家ID")
                    break
                time.sleep(0.1)
        else:
            print("警告: 主机无法连接到本地服务器，使用默认玩家ID")
        
        # 切换到大厅
        self.lobby = Lobby(self.screen, is_host=True)
        self.lobby.set_local_player_id(self.local_player_id)
        self.update_lobby_players()
        self.state = "lobby"
    
    def start_client(self):
        """启动客户端"""
        # 显示IP输入界面
        ip_input = IPInput(self.screen)
        
        # 开始发现服务器
        discovery_thread = threading.Thread(target=ip_input.discover_servers, daemon=True)
        discovery_thread.start()
        
        # 切换到IP输入状态
        self.state = "ip_input"
        self.ip_input = ip_input
    
    def start_single_player(self):
        """启动单人游戏（AI对战）"""
        self.is_host = False  # 单人模式不需要服务器
        self.local_player_id = 0
        
        # 添加玩家和AI
        self.fighting_world.add_fighter(0)  # 玩家
        self.fighting_world.add_fighter(1)  # AI
        
        # 创建AI控制器
        player_fighter = self.fighting_world.fighters[0]
        ai_fighter = self.fighting_world.fighters[1]
        self.ai_controller = FightingAIController(ai_fighter, player_fighter)
        
        # 创建HUD
        self.hud = FightingHUD(self.screen, self.local_player_id)
        
        # 直接开始游戏
        self.fighting_world.start_game()
        self.state = "game"
    
    def _can_start_game(self) -> bool:
        """检查是否可以开始游戏（必须2人且都准备）"""
        if not self.server:
            return False
        
        players = self.server.get_connected_players()
        # 只检查前2个槽位（格斗游戏限制为2人）
        occupied_count = 0
        ready_count = 0
        
        for i in range(min(MAX_FIGHTING_PLAYERS, len(players))):
            if players[i].get('occupied', False):
                occupied_count += 1
                if players[i].get('ready', False):
                    ready_count += 1
        
        return occupied_count == MAX_FIGHTING_PLAYERS and ready_count == MAX_FIGHTING_PLAYERS
    
    def start_game(self):
        """开始游戏"""
        if self.is_host:
            # 确保只有2个玩家
            players = self.server.get_connected_players()
            for i in range(MAX_FIGHTING_PLAYERS):
                if i < len(players) and players[i].get('occupied', False):
                    player_id = players[i]['player_id']
                    if player_id not in self.fighting_world.fighters:
                        self.fighting_world.add_fighter(player_id)
            
            # 通知客户端游戏开始
            if self.server:
                self.server.start_game()
        
        # 创建HUD
        self.hud = FightingHUD(self.screen, self.local_player_id)
        
        # 开始游戏
        self.fighting_world.start_game()
        self.state = "game"
    
    def on_game_state_received(self, state: dict):
        """接收到游戏状态更新"""
        # 客户端同步状态
        if not self.is_host:
            self.fighting_world.apply_game_state(state)
        # 主机也接收（用于本地客户端同步）
        elif self.client:
            self.fighting_world.apply_game_state(state)
    
    def on_game_started(self):
        """游戏开始（客户端）"""
        # 创建HUD
        if self.hud is None:
            self.hud = FightingHUD(self.screen, self.local_player_id)
        
        # 开始游戏
        self.fighting_world.start_game()
        self.state = "game"
    
    def on_game_ended(self, winner_id: int):
        """游戏结束"""
        self.fighting_world.game_over = True
        self.fighting_world.winner_id = winner_id
        self.state = "game_over"
    
    def on_disconnected(self):
        """断开连接"""
        print("与服务器断开连接")
        self.back_to_menu()
    
    def on_lobby_update(self, players: list):
        """接收大厅更新"""
        if self.lobby:
            # 格斗游戏限制为2人
            self.lobby.set_players(players, max_players=MAX_FIGHTING_PLAYERS)
    
    def process_player_inputs(self, inputs: dict):
        """处理玩家输入（服务器回调，统一处理所有输入）"""
        if not self.fighting_world.game_started or self.fighting_world.game_over:
            return
        
        for player_id, input_data in inputs.items():
            if player_id not in self.fighting_world.fighters:
                continue
            
            self.fighting_world.process_input(player_id, input_data)
    
    def get_game_state(self) -> dict:
        """获取游戏状态（服务器回调）"""
        return self.fighting_world.get_game_state()
    
    def update_lobby_players(self):
        """更新大厅玩家列表"""
        if self.server and self.lobby:
            players = self.server.get_connected_players()
            # 格斗游戏限制为2人
            self.lobby.set_players(players, max_players=MAX_FIGHTING_PLAYERS)
    
    def _show_error_message(self, message: str):
        """显示错误消息"""
        self.screen.fill((20, 20, 40))
        from ui.font_utils import get_font
        
        error_font = get_font(36)
        hint_font = get_font(24)
        
        lines = message.split('\n')
        y_offset = SCREEN_HEIGHT // 2 - 30
        
        for i, line in enumerate(lines):
            error_text = error_font.render(line, True, RED)
            error_rect = error_text.get_rect(center=(SCREEN_WIDTH // 2, y_offset + i * 50))
            self.screen.blit(error_text, error_rect)
        
        hint_text = hint_font.render("按任意键返回主菜单", True, GRAY)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        self.screen.blit(hint_text, hint_rect)
        pygame.display.flip()
        
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN or event.type == pygame.QUIT:
                    waiting = False
    
    def back_to_menu(self):
        """返回主菜单"""
        # 清理网络连接
        if self.server:
            self.server.stop()
            self.server = None
        
        if self.client:
            self.client.disconnect()
            self.client = None
        
        # 重置游戏世界
        self.fighting_world = FightingWorld()
        self.is_host = False
        self.local_player_id = None
        self.hud = None
        self.lobby = None
        self.ip_input = None
        self.ai_controller = None  # 清理AI控制器
        self.state = "menu"
    
    def cleanup(self):
        """清理资源"""
        if self.server:
            self.server.stop()
        if self.client:
            self.client.disconnect()


def get_local_ip():
    """获取本地IP地址"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "localhost"


if __name__ == "__main__":
    app = FightingGameApp()
    
    # 显示启动信息
    print("=" * 50)
    print("双人横版格斗游戏")
    print("=" * 50)
    print(f"本地IP地址: {get_local_ip()}")
    print(f"端口: {NETWORK_PORT}")
    print("=" * 50)
    print("操作说明:")
    print("移动: A/D 或 ←/→")
    print("跳跃: W 或 ↑")
    print("下蹲: S 或 ↓")
    print("轻攻击: J")
    print("重攻击: K")
    print("防御: L (按住)")
    print("技能1: U")
    print("技能2: I")
    print("=" * 50)
    
    app.run()

