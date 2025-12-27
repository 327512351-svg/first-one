"""
4人坦克大战游戏 - 主程序
"""
import pygame
import sys
import socket
import threading
from typing import Optional

from engine.config import *
from engine.game_world import GameWorld
from network.server import GameServer
from network.client import GameClient
from network.protocol import create_game_end
from ui.menu import Menu
from ui.lobby import Lobby
from ui.hud import HUD
from ui.ip_input import IPInput
from ai.ai_controller import AIController


class GameApp:
    """游戏应用主类"""
    
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("4人坦克大战")
        self.clock = pygame.time.Clock()
        
        # 游戏状态
        self.state = "menu"  # menu, ip_input, lobby, game, game_over
        
        # 游戏世界
        self.game_world = GameWorld()
        
        # 网络
        self.server: Optional[GameServer] = None
        self.client: Optional[GameClient] = None
        self.is_host = False
        self.local_player_id = None
        
        # UI
        self.menu = Menu(self.screen)
        self.lobby: Optional[Lobby] = None
        self.hud: Optional[HUD] = None
        self.ip_input: Optional[IPInput] = None
        
        # AI
        self.ai_controllers = []
        
        # 输入状态
        self.input_state = {
            "move_up": False,
            "move_down": False,
            "move_left": False,
            "move_right": False,
            "shoot": False
        }
        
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
                    # 获取IP地址并连接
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
                        # 等待加入响应（最多等待2秒）
                        import time
                        start_time = time.time()
                        while time.time() - start_time < 2.0:
                            if self.client.player_id is not None:
                                # 成功加入
                                self.local_player_id = self.client.player_id
                                self.lobby = Lobby(self.screen, is_host=False)
                                self.lobby.set_local_player_id(self.local_player_id)
                                self.state = "lobby"
                                break
                            elif not self.client.connected:
                                # 连接已断开（可能是服务器拒绝）
                                self._show_error_message(f"连接被拒绝\n服务器可能已满或已关闭")
                                self.client = None
                                return
                            time.sleep(0.1)
                        else:
                            # 超时未收到响应
                            if self.client.player_id is None:
                                self._show_error_message(f"连接超时\n请检查网络连接和主机IP地址")
                                self.client.disconnect()
                                self.client = None
                    else:
                        # 显示连接失败提示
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
                    self.start_game()
                elif action == "select_slot":
                    # 选择空位
                    if self.lobby.selected_slot is not None and self.client:
                        self.client.send_select_slot(self.lobby.selected_slot)
                elif action == "back":
                    self.back_to_menu()
        
        elif self.state == "game":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w or event.key == pygame.K_UP:
                    self.input_state["move_up"] = True
                elif event.key == pygame.K_s or event.key == pygame.K_DOWN:
                    self.input_state["move_down"] = True
                elif event.key == pygame.K_a or event.key == pygame.K_LEFT:
                    self.input_state["move_left"] = True
                elif event.key == pygame.K_d or event.key == pygame.K_RIGHT:
                    self.input_state["move_right"] = True
                elif event.key == pygame.K_SPACE:
                    self.input_state["shoot"] = True
                elif event.key == pygame.K_ESCAPE:
                    self.back_to_menu()
            
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_w or event.key == pygame.K_UP:
                    self.input_state["move_up"] = False
                elif event.key == pygame.K_s or event.key == pygame.K_DOWN:
                    self.input_state["move_down"] = False
                elif event.key == pygame.K_a or event.key == pygame.K_LEFT:
                    self.input_state["move_left"] = False
                elif event.key == pygame.K_d or event.key == pygame.K_RIGHT:
                    self.input_state["move_right"] = False
        
        elif self.state == "game_over":
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.back_to_menu()
    
    def update(self):
        """更新游戏状态"""
        if self.state == "game":
            # 处理输入
            if self.local_player_id is not None and self.local_player_id in self.game_world.tanks:
                tank = self.game_world.tanks[self.local_player_id]
                
                # 只有活着的坦克才能移动和射击
                if not tank.is_alive:
                    # 清空输入状态，避免死亡后仍响应输入
                    self.input_state["move_up"] = False
                    self.input_state["move_down"] = False
                    self.input_state["move_left"] = False
                    self.input_state["move_right"] = False
                    self.input_state["shoot"] = False
                else:
                    # 如果是单人游戏或没有服务器，直接处理输入
                    if not self.server or not self.client:
                        # 单人游戏模式：直接处理输入
                        if self.input_state["move_up"]:
                            tank.move_up()
                        if self.input_state["move_down"]:
                            tank.move_down()
                        if self.input_state["move_left"]:
                            tank.move_left()
                        if self.input_state["move_right"]:
                            tank.move_right()
                        
                        if self.input_state["shoot"]:
                            bullet = tank.shoot()
                            if bullet:
                                self.game_world.add_bullet(bullet)
                            self.input_state["shoot"] = False
                    else:
                        # 多人游戏模式：发送输入到服务器
                        inputs = {
                            "move_up": self.input_state["move_up"],
                            "move_down": self.input_state["move_down"],
                            "move_left": self.input_state["move_left"],
                            "move_right": self.input_state["move_right"],
                            "shoot": self.input_state["shoot"]
                        }
                        self.client.send_input(inputs)
                        
                        # 重置射击状态（只发送一次）
                        if self.input_state["shoot"]:
                            self.input_state["shoot"] = False
            
            # 更新AI（仅在主机上）
            if self.is_host:
                for ai in self.ai_controllers:
                    bullet = ai.update()
                    if bullet:
                        self.game_world.add_bullet(bullet)
            
            # 更新游戏世界
            # 单人游戏：直接更新
            # 多人游戏：主机更新，客户端通过服务器同步
            if not self.server or self.is_host:
                self.game_world.update()
                
                # 检查游戏结束
                if self.game_world.game_over:
                    self.state = "game_over"
                    if self.server:
                        self.server.broadcast(create_game_end(self.game_world.winner_id))
    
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
            self.game_world.draw(self.screen)
            
            # 绘制HUD
            if self.hud:
                self.hud.draw(
                    self.game_world.tanks,
                    self.game_world.game_over,
                    self.game_world.winner_id
                )
        
        elif self.state == "game_over":
            # 绘制游戏世界
            self.game_world.draw(self.screen)
            
            # 绘制HUD（包含游戏结束画面）
            if self.hud:
                self.hud.draw(
                    self.game_world.tanks,
                    True,
                    self.game_world.winner_id
                )
        
        pygame.display.flip()
    
    def start_host(self):
        """启动主机"""
        self.is_host = True
        self.local_player_id = 0
        
        # 创建服务器（添加输入处理回调）
        self.server = GameServer(
            game_world_callback=self.get_game_state,
            game_world_update_callback=self.process_player_inputs
        )
        self.server.start()
        
        # 添加本地玩家坦克
        self.game_world.add_tank(self.local_player_id)
        
        # 创建客户端连接到本地服务器（主机也作为客户端）
        self.client = GameClient()
        self.client.on_game_state_received = self.on_game_state_received
        self.client.on_game_started = self.on_game_started
        self.client.on_game_ended = self.on_game_ended
        self.client.on_disconnected = self.on_disconnected
        self.client.on_lobby_update = self.on_lobby_update
        
        # 连接到本地服务器
        if self.client.connect("localhost", NETWORK_PORT):
            import time
            # 等待连接响应（最多等待1秒）
            start_time = time.time()
            while time.time() - start_time < 1.0:
                if self.client.player_id is not None:
                    self.local_player_id = self.client.player_id
                    break
                elif not self.client.connected:
                    # 连接失败，使用默认ID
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
        
        # 开始发现服务器（在后台线程中）
        import threading
        discovery_thread = threading.Thread(target=ip_input.discover_servers, daemon=True)
        discovery_thread.start()
        
        # 切换到IP输入状态
        self.state = "ip_input"
        self.ip_input = ip_input
    
    def _show_error_message(self, message: str):
        """显示错误消息"""
        self.screen.fill((20, 20, 40))
        from ui.font_utils import get_font
        
        error_font = get_font(36)
        hint_font = get_font(24)
        
        # 分行显示消息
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
        
        # 等待按键
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN or event.type == pygame.QUIT:
                    waiting = False
    
    def start_single_player(self):
        """启动单人游戏（AI对战）"""
        self.is_host = True
        self.local_player_id = 0
        
        # 添加本地玩家
        self.game_world.add_tank(self.local_player_id)
        
        # 添加AI玩家
        for i in range(1, 4):
            tank = self.game_world.add_tank(i)
            ai = AIController(tank, [self.game_world.tanks[self.local_player_id]], self.game_world.walls)
            self.ai_controllers.append(ai)
        
        # 直接开始游戏
        self.hud = HUD(self.screen, self.local_player_id)
        self.game_world.start_game()
        self.state = "game"
    
    def start_game(self):
        """开始游戏"""
        if self.is_host:
            # 主机：填充AI玩家到4人
            current_players = len(self.game_world.tanks)
            for i in range(current_players, MAX_PLAYERS):
                tank = self.game_world.add_tank(i)
                # 创建AI控制器
                human_tanks = [t for t in self.game_world.tanks.values() if not t.is_ai]
                ai = AIController(tank, human_tanks, self.game_world.walls)
                self.ai_controllers.append(ai)
            
            # 通知客户端游戏开始
            if self.server:
                self.server.start_game()
        
        # 创建HUD
        self.hud = HUD(self.screen, self.local_player_id)
        
        # 开始游戏
        self.game_world.start_game()
        self.state = "game"
    
    def on_game_state_received(self, state: dict):
        """接收到游戏状态更新（主机和客户端都接收）"""
        # 主机和客户端都通过服务器同步状态
        self.game_world.apply_game_state(state)
    
    def on_game_started(self):
        """游戏开始（客户端）"""
        # 创建HUD
        if self.hud is None:
            self.hud = HUD(self.screen, self.local_player_id)
        
        # 开始游戏
        self.game_world.start_game()
        self.state = "game"
    
    def on_game_ended(self, winner_id: int):
        """游戏结束（客户端）"""
        self.game_world.game_over = True
        self.game_world.winner_id = winner_id
        self.state = "game_over"
    
    def on_disconnected(self):
        """断开连接"""
        print("与服务器断开连接")
        self.back_to_menu()
    
    def on_lobby_update(self, players: list):
        """接收大厅更新"""
        if self.lobby:
            self.lobby.set_players(players)
    
    def process_player_inputs(self, inputs: dict):
        """处理玩家输入（服务器回调，统一处理所有输入）"""
        if not self.game_world.game_started or self.game_world.game_over:
            return
        
        for player_id, input_data in inputs.items():
            if player_id not in self.game_world.tanks:
                continue
            
            tank = self.game_world.tanks[player_id]
            
            # 只有活着的坦克才能移动和射击
            if not tank.is_alive:
                continue
            
            # 处理移动输入
            if input_data.get("move_up"):
                tank.move_up()
            if input_data.get("move_down"):
                tank.move_down()
            if input_data.get("move_left"):
                tank.move_left()
            if input_data.get("move_right"):
                tank.move_right()
            
            # 处理射击输入
            if input_data.get("shoot"):
                bullet = tank.shoot()
                if bullet:
                    self.game_world.add_bullet(bullet)
    
    def get_game_state(self) -> dict:
        """获取游戏状态（服务器回调）"""
        return self.game_world.get_game_state()
    
    def update_lobby_players(self):
        """更新大厅玩家列表"""
        if self.server and self.lobby:
            players = self.server.get_connected_players()
            self.lobby.set_players(players)
    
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
        self.game_world = GameWorld()
        self.ai_controllers.clear()
        self.is_host = False
        self.local_player_id = None
        self.hud = None
        self.lobby = None
        self.ip_input = None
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
    app = GameApp()
    
    # 显示启动信息
    print("=" * 50)
    print("4人坦克大战游戏")
    print("=" * 50)
    print(f"本地IP地址: {get_local_ip()}")
    print(f"端口: {NETWORK_PORT}")
    print("=" * 50)
    
    app.run()

