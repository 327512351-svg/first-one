"""
游戏服务器 - 主机服务器
"""
import socket
import threading
import time
import json
from typing import Dict, Optional
from network.protocol import *
from network.discovery import ServerBroadcaster
from engine.config import NETWORK_PORT, NETWORK_BUFFER_SIZE, NETWORK_TICK_RATE, MAX_PLAYERS


class ClientConnection:
    """客户端连接"""
    
    def __init__(self, sock: socket.socket, address: tuple, player_id: int):
        self.sock = sock
        self.address = address
        self.player_id = player_id
        self.player_name = f"Player {player_id + 1}"
        self.connected = True
        self.last_ping = time.time()
        self.ready = False
    
    def send(self, message: Message):
        """发送消息"""
        if not self.connected:
            return False
        
        try:
            data = message.to_json().encode('utf-8')
            # 添加长度前缀
            length = len(data).to_bytes(4, 'big')
            self.sock.sendall(length + data)
            return True
        except Exception as e:
            print(f"发送消息失败: {e}")
            self.connected = False
            return False
    
    def close(self):
        """关闭连接"""
        self.connected = False
        try:
            self.sock.close()
        except:
            pass


class GameServer:
    """游戏服务器类"""
    
    def __init__(self, game_world_callback=None, game_world_update_callback=None):
        """
        初始化服务器
        :param game_world_callback: 获取游戏世界的回调函数
        :param game_world_update_callback: 更新游戏世界的回调函数（处理输入）
        """
        self.sock = None
        self.running = False
        self.clients: Dict[int, ClientConnection] = {}
        self.next_player_id = 0
        self.game_world_callback = game_world_callback
        self.game_world_update_callback = game_world_update_callback
        self.server_thread = None
        self.broadcast_thread = None
        self.broadcaster: Optional[ServerBroadcaster] = None
        
        # 玩家输入存储（统一处理）
        self.player_inputs: Dict[int, dict] = {}  # player_id -> input dict
        self.input_lock = threading.Lock()
        
        # 大厅更新线程
        self.lobby_update_thread = None
        
    def start(self, host: str = '0.0.0.0', port: int = NETWORK_PORT):
        """启动服务器"""
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((host, port))
        self.sock.listen(MAX_PLAYERS)  # 最多MAX_PLAYERS个客户端
        self.sock.settimeout(1.0)  # 设置超时以便检查running状态
        
        self.running = True
        
        # 启动服务器线程
        self.server_thread = threading.Thread(target=self._accept_clients, daemon=True)
        self.server_thread.start()
        
        # 启动广播线程
        self.broadcast_thread = threading.Thread(target=self._broadcast_loop, daemon=True)
        self.broadcast_thread.start()
        
        # 启动大厅更新线程
        self.lobby_update_thread = threading.Thread(target=self._lobby_update_loop, daemon=True)
        self.lobby_update_thread.start()
        
        # 启动UDP广播
        try:
            # 获取本机IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            
            self.broadcaster = ServerBroadcaster(local_ip, "坦克大战服务器")
            self.broadcaster.update_players(len(self.clients), MAX_PLAYERS)
            self.broadcaster.start()
        except Exception as e:
            print(f"启动UDP广播失败: {e}")
            # 广播失败不影响服务器运行
        
        print(f"服务器已启动，监听 {host}:{port}")
    
    def stop(self):
        """停止服务器"""
        self.running = False
        
        # 停止UDP广播
        if self.broadcaster:
            self.broadcaster.stop()
        
        if self.sock:
            try:
                self.sock.close()
            except:
                pass
        
        # 关闭所有客户端连接
        for client in list(self.clients.values()):
            client.close()
        self.clients.clear()
    
    def _accept_clients(self):
        """接受客户端连接"""
        while self.running:
            try:
                client_sock, address = self.sock.accept()
                client_sock.settimeout(5.0)
                
                # 检查是否已满
                # 注意：格斗游戏会在主程序中限制为2人，但服务器仍使用MAX_PLAYERS
                if len(self.clients) >= MAX_PLAYERS:
                    # 发送错误响应后再关闭
                    try:
                        error_response = create_join_response(
                            success=False, 
                            error=f"服务器已满，最多支持{MAX_PLAYERS}人"
                        )
                        data = error_response.to_json().encode('utf-8')
                        length = len(data).to_bytes(4, 'big')
                        client_sock.sendall(length + data)
                    except:
                        pass
                    client_sock.close()
                    print(f"拒绝连接: {address} (服务器已满)")
                    continue
                
                # 分配玩家ID
                player_id = self.next_player_id
                self.next_player_id += 1
                
                # 创建客户端连接
                client = ClientConnection(client_sock, address, player_id)
                self.clients[player_id] = client
                
                # 更新广播玩家数量
                if self.broadcaster:
                    self.broadcaster.update_players(len(self.clients), MAX_PLAYERS)
                
                # 发送加入响应
                response = create_join_response(success=True, player_id=player_id)
                client.send(response)
                
                print(f"客户端连接: {address}, 玩家ID: {player_id}")
                
                # 启动客户端处理线程
                thread = threading.Thread(
                    target=self._handle_client,
                    args=(client,),
                    daemon=True
                )
                thread.start()
                
            except socket.timeout:
                continue
            except Exception as e:
                if self.running:
                    print(f"接受连接错误: {e}")
    
    def _handle_client(self, client: ClientConnection):
        """处理客户端消息"""
        buffer = b''
        
        while self.running and client.connected:
            try:
                # 接收数据
                data = client.sock.recv(NETWORK_BUFFER_SIZE)
                if not data:
                    break
                
                buffer += data
                
                # 处理完整消息
                while len(buffer) >= 4:
                    # 读取消息长度
                    length = int.from_bytes(buffer[:4], 'big')
                    if len(buffer) < 4 + length:
                        break
                    
                    # 解析消息
                    message_json = buffer[4:4+length].decode('utf-8')
                    buffer = buffer[4+length:]
                    
                    try:
                        message = Message.from_json(message_json)
                        self._process_message(client, message)
                    except Exception as e:
                        print(f"处理消息错误: {e}")
                
            except socket.timeout:
                # 检查连接是否超时
                if time.time() - client.last_ping > 10:
                    break
                continue
            except Exception as e:
                print(f"客户端处理错误: {e}")
                break
        
        # 客户端断开
        self._disconnect_client(client)
    
    def _process_message(self, client: ClientConnection, message: Message):
        """处理消息"""
        if message.type == MessageType.PLAYER_INPUT:
            # 存储玩家输入（统一处理）
            with self.input_lock:
                self.player_inputs[client.player_id] = message.data
        elif message.type == MessageType.PING:
            # 心跳响应
            client.last_ping = time.time()
            client.send(create_pong())
        elif message.type == MessageType.PLAYER_READY:
            # 玩家准备
            client.ready = message.data.get("ready", False)
        elif message.type == MessageType.SELECT_SLOT:
            # 选择空位（重新分配玩家ID）
            slot_id = message.data.get("slot_id")
            if slot_id is not None and 0 <= slot_id < MAX_PLAYERS:
                # 检查空位是否可用
                slot_taken = any(c.player_id == slot_id for c in self.clients.values())
                if not slot_taken:
                    old_id = client.player_id
                    client.player_id = slot_id
                    # 更新客户端字典
                    if old_id in self.clients:
                        del self.clients[old_id]
                    self.clients[slot_id] = client
                    # 发送新的玩家ID
                    response = create_join_response(success=True, player_id=slot_id)
                    client.send(response)
        elif message.type == MessageType.DISCONNECT:
            # 客户端主动断开
            self._disconnect_client(client)
    
    def _disconnect_client(self, client: ClientConnection):
        """断开客户端"""
        if client.player_id in self.clients:
            del self.clients[client.player_id]
        
        # 更新广播玩家数量
        if self.broadcaster:
            self.broadcaster.update_players(len(self.clients), MAX_PLAYERS)
        
        client.close()
        print(f"客户端断开: 玩家ID {client.player_id}")
    
    def _broadcast_loop(self):
        """广播游戏状态循环"""
        tick_interval = 1.0 / NETWORK_TICK_RATE
        
        while self.running:
            start_time = time.time()
            
            # 统一处理所有玩家输入
            if self.game_world_update_callback:
                with self.input_lock:
                    inputs_copy = dict(self.player_inputs)
                    # 清空输入（已处理）
                    self.player_inputs.clear()
                
                # 调用更新回调处理输入
                if inputs_copy:
                    self.game_world_update_callback(inputs_copy)
            
            # 获取游戏状态
            if self.game_world_callback:
                game_state = self.game_world_callback()
                if game_state:
                    message = create_game_state(game_state)
                    # 广播给所有客户端（包括主机）
                    self.broadcast(message)
            
            # 控制帧率
            elapsed = time.time() - start_time
            sleep_time = max(0, tick_interval - elapsed)
            time.sleep(sleep_time)
    
    def _lobby_update_loop(self):
        """大厅更新循环"""
        while self.running:
            time.sleep(1.0)  # 每秒更新一次
            
            # 发送大厅更新
            players = self.get_connected_players()
            message = create_lobby_update(players)
            self.broadcast(message)
    
    def broadcast(self, message: Message, exclude_player_id: int = None):
        """广播消息给所有客户端（包括主机）"""
        for player_id, client in list(self.clients.items()):
            if exclude_player_id is not None and player_id == exclude_player_id:
                continue
            client.send(message)
    
    def get_player_input(self, player_id: int) -> Optional[dict]:
        """获取玩家输入（需要在客户端处理中实现）"""
        # 这个方法需要在客户端消息处理中实现
        return None
    
    def get_connected_players(self) -> list:
        """获取已连接的玩家列表（包括空位）"""
        # 创建所有玩家槽位的列表
        players = []
        for i in range(MAX_PLAYERS):
            # 查找是否有玩家在这个槽位
            client = next((c for c in self.clients.values() if c.player_id == i), None)
            if client:
                players.append({
                    "player_id": client.player_id,
                    "player_name": client.player_name,
                    "ready": client.ready,
                    "occupied": True
                })
            else:
                players.append({
                    "player_id": i,
                    "player_name": None,
                    "ready": False,
                    "occupied": False
                })
        return players
    
    def start_game(self):
        """开始游戏"""
        message = create_game_start()
        self.broadcast(message)

