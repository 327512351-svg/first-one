"""
服务器发现模块 - UDP广播自动发现
"""
import socket
import threading
import time
import json
from typing import List, Dict, Optional
from engine.config import NETWORK_BROADCAST_PORT, NETWORK_PORT, NETWORK_BROADCAST_INTERVAL


class ServerDiscovery:
    """服务器发现类 - 客户端使用"""
    
    def __init__(self):
        self.discovered_servers: List[Dict[str, any]] = []
        self.running = False
        self.discovery_socket = None
        self.discovery_thread = None
    
    def start_discovery(self, timeout: float = 3.0) -> List[Dict[str, any]]:
        """
        开始发现服务器
        :param timeout: 超时时间（秒）
        :return: 发现的服务器列表 [{"ip": "192.168.1.100", "name": "Player 1"}]
        """
        self.discovered_servers = []
        self.running = True
        
        try:
            # 创建UDP socket
            self.discovery_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.discovery_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.discovery_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            self.discovery_socket.settimeout(0.5)
            
            # 启动接收线程
            self.discovery_thread = threading.Thread(target=self._listen_for_broadcasts, daemon=True)
            self.discovery_thread.start()
            
            # 等待发现
            time.sleep(timeout)
            self.running = False
            
        except Exception as e:
            print(f"服务器发现错误: {e}")
            self.running = False
        
        finally:
            if self.discovery_socket:
                try:
                    self.discovery_socket.close()
                except:
                    pass
        
        return self.discovered_servers
    
    def _listen_for_broadcasts(self):
        """监听广播消息"""
        try:
            # 绑定到广播端口
            self.discovery_socket.bind(('', NETWORK_BROADCAST_PORT))
        except:
            # 如果绑定失败，尝试绑定到随机端口
            try:
                self.discovery_socket.bind(('', 0))
            except:
                return
        
        while self.running:
            try:
                data, addr = self.discovery_socket.recvfrom(1024)
                server_info = json.loads(data.decode('utf-8'))
                
                # 检查是否已存在
                server_ip = addr[0]
                exists = any(s['ip'] == server_ip for s in self.discovered_servers)
                
                if not exists:
                    self.discovered_servers.append({
                        'ip': server_ip,
                        'name': server_info.get('name', f'服务器 {server_ip}'),
                        'players': server_info.get('players', 0),
                        'max_players': server_info.get('max_players', 4)
                    })
            except socket.timeout:
                continue
            except Exception as e:
                if self.running:
                    # 静默处理错误，避免干扰用户体验
                    pass
                break


class ServerBroadcaster:
    """服务器广播类 - 服务器使用"""
    
    def __init__(self, server_ip: str, server_name: str = "坦克大战服务器"):
        self.server_ip = server_ip
        self.server_name = server_name
        self.running = False
        self.broadcast_socket = None
        self.broadcast_thread = None
        self.current_players = 0
        self.max_players = 4
    
    def start(self):
        """开始广播"""
        self.running = True
        try:
            self.broadcast_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.broadcast_socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
            
            self.broadcast_thread = threading.Thread(target=self._broadcast_loop, daemon=True)
            self.broadcast_thread.start()
        except Exception as e:
            print(f"启动广播失败: {e}")
    
    def stop(self):
        """停止广播"""
        self.running = False
        if self.broadcast_socket:
            try:
                self.broadcast_socket.close()
            except:
                pass
    
    def update_players(self, current: int, max_players: int = 4):
        """更新玩家数量"""
        self.current_players = current
        self.max_players = max_players
    
    def _broadcast_loop(self):
        """广播循环"""
        while self.running:
            try:
                message = json.dumps({
                    'name': self.server_name,
                    'ip': self.server_ip,
                    'port': NETWORK_PORT,
                    'players': self.current_players,
                    'max_players': self.max_players
                }).encode('utf-8')
                
                # 广播到局域网
                self.broadcast_socket.sendto(message, ('<broadcast>', NETWORK_BROADCAST_PORT))
                time.sleep(NETWORK_BROADCAST_INTERVAL)
            except Exception as e:
                if self.running:
                    # 静默处理错误
                    pass
                time.sleep(NETWORK_BROADCAST_INTERVAL)

