"""
游戏客户端 - 连接到服务器
"""
import socket
import threading
import time
from typing import Optional, Callable
from network.protocol import *
from engine.config import NETWORK_BUFFER_SIZE, NETWORK_TIMEOUT


class GameClient:
    """游戏客户端类"""
    
    def __init__(self):
        self.sock = None
        self.connected = False
        self.player_id = None
        self.server_address = None
        self.running = False
        
        # 回调函数
        self.on_game_state_received: Optional[Callable] = None
        self.on_game_started: Optional[Callable] = None
        self.on_game_ended: Optional[Callable] = None
        self.on_disconnected: Optional[Callable] = None
        self.on_lobby_update: Optional[Callable] = None
        
        # 接收线程
        self.receive_thread = None
        
        # 输入队列（用于发送）
        self.input_queue = []
        self.input_lock = threading.Lock()
    
    def connect(self, host: str, port: int, player_name: str = "Player") -> bool:
        """
        连接到服务器
        :param host: 服务器地址
        :param port: 服务器端口
        :param player_name: 玩家名称
        :return: 是否连接成功
        """
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(NETWORK_TIMEOUT)
            self.sock.connect((host, port))
            
            self.server_address = (host, port)
            self.connected = True
            self.running = True
            
            # 发送加入请求
            join_msg = create_join_request(player_name)
            self._send_message(join_msg)
            
            # 启动接收线程
            self.receive_thread = threading.Thread(target=self._receive_loop, daemon=True)
            self.receive_thread.start()
            
            # 等待加入响应
            time.sleep(0.1)
            
            return True
            
        except Exception as e:
            print(f"连接服务器失败: {e}")
            self.connected = False
            return False
    
    def disconnect(self):
        """断开连接"""
        self.running = False
        self.connected = False
        
        if self.sock:
            try:
                if self.player_id is not None:
                    msg = create_disconnect(self.player_id)
                    self._send_message(msg)
                self.sock.close()
            except:
                pass
        
        if self.on_disconnected:
            self.on_disconnected()
    
    def _send_message(self, message: Message) -> bool:
        """发送消息"""
        if not self.connected or not self.sock:
            return False
        
        try:
            data = message.to_json().encode('utf-8')
            length = len(data).to_bytes(4, 'big')
            self.sock.sendall(length + data)
            return True
        except Exception as e:
            print(f"发送消息失败: {e}")
            self.connected = False
            return False
    
    def _receive_loop(self):
        """接收消息循环"""
        buffer = b''
        
        while self.running and self.connected:
            try:
                data = self.sock.recv(NETWORK_BUFFER_SIZE)
                if not data:
                    break
                
                buffer += data
                
                # 处理完整消息
                while len(buffer) >= 4:
                    length = int.from_bytes(buffer[:4], 'big')
                    if len(buffer) < 4 + length:
                        break
                    
                    message_json = buffer[4:4+length].decode('utf-8')
                    buffer = buffer[4+length:]
                    
                    try:
                        message = Message.from_json(message_json)
                        self._process_message(message)
                    except Exception as e:
                        print(f"处理消息错误: {e}")
                
            except socket.timeout:
                # 发送心跳
                self._send_message(create_ping())
                continue
            except Exception as e:
                print(f"接收消息错误: {e}")
                break
        
        # 断开连接
        self.disconnect()
    
    def _process_message(self, message: Message):
        """处理接收到的消息"""
        if message.type == MessageType.JOIN_RESPONSE:
            # 加入响应
            if message.data.get("success"):
                self.player_id = message.data.get("player_id")
                print(f"成功加入游戏，玩家ID: {self.player_id}")
            else:
                error = message.data.get("error", "未知错误")
                print(f"加入游戏失败: {error}")
                # 设置一个标志，让主程序知道连接被拒绝
                self.connected = False
                self.disconnect()
        
        elif message.type == MessageType.GAME_STATE:
            # 游戏状态更新
            if self.on_game_state_received:
                self.on_game_state_received(message.data)
        
        elif message.type == MessageType.GAME_START:
            # 游戏开始
            if self.on_game_started:
                self.on_game_started()
        
        elif message.type == MessageType.GAME_END:
            # 游戏结束
            winner_id = message.data.get("winner_id")
            if self.on_game_ended:
                self.on_game_ended(winner_id)
        
        elif message.type == MessageType.PONG:
            # 心跳响应
            pass
        
        elif message.type == MessageType.LOBBY_UPDATE:
            # 大厅更新
            if self.on_lobby_update:
                players = message.data.get("players", [])
                self.on_lobby_update(players)
        
        elif message.type == MessageType.JOIN_RESPONSE:
            # 重新分配玩家ID（空位选择后）
            if message.data.get("success"):
                new_player_id = message.data.get("player_id")
                if new_player_id is not None:
                    self.player_id = new_player_id
                    print(f"玩家ID已更新为: {self.player_id}")
    
    def send_input(self, inputs: dict):
        """
        发送玩家输入
        :param inputs: 输入字典，包含 move_forward, move_backward, rotate_left, rotate_right, shoot
        """
        if not self.connected or self.player_id is None:
            return
        
        message = create_player_input(self.player_id, inputs)
        self._send_message(message)
    
    def send_ready(self, ready: bool = True):
        """发送准备状态"""
        if not self.connected:
            return
        
        message = Message(MessageType.PLAYER_READY, {"ready": ready}, self.player_id)
        self._send_message(message)
    
    def send_select_slot(self, slot_id: int):
        """发送选择空位请求"""
        if not self.connected:
            return
        
        message = create_select_slot(slot_id)
        self._send_message(message)

