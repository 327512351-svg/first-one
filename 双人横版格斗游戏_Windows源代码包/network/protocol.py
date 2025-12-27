"""
网络协议定义
定义客户端和服务器之间的消息格式
"""
import json
from enum import Enum
from typing import Dict, Any, Optional


class MessageType(Enum):
    """消息类型枚举"""
    # 连接相关
    JOIN_REQUEST = "JOIN_REQUEST"  # 客户端请求加入
    JOIN_RESPONSE = "JOIN_RESPONSE"  # 服务器响应加入请求
    DISCONNECT = "DISCONNECT"  # 断开连接
    
    # 游戏状态
    GAME_STATE = "GAME_STATE"  # 服务器广播游戏状态
    PLAYER_INPUT = "PLAYER_INPUT"  # 客户端发送输入
    
    # 游戏控制
    GAME_START = "GAME_START"  # 游戏开始
    GAME_END = "GAME_END"  # 游戏结束
    PLAYER_READY = "PLAYER_READY"  # 玩家准备
    LOBBY_UPDATE = "LOBBY_UPDATE"  # 大厅更新
    SELECT_SLOT = "SELECT_SLOT"  # 选择空位
    
    # 心跳
    PING = "PING"  # 心跳包
    PONG = "PONG"  # 心跳响应


class Message:
    """消息基类"""
    
    def __init__(self, msg_type: MessageType, data: Dict[str, Any] = None, player_id: int = None):
        self.type = msg_type
        self.data = data or {}
        self.player_id = player_id
    
    def to_json(self) -> str:
        """序列化为JSON字符串"""
        return json.dumps({
            "type": self.type.value,
            "data": self.data,
            "player_id": self.player_id
        })
    
    @classmethod
    def from_json(cls, json_str: str) -> 'Message':
        """从JSON字符串反序列化"""
        obj = json.loads(json_str)
        return cls(
            msg_type=MessageType(obj["type"]),
            data=obj.get("data", {}),
            player_id=obj.get("player_id")
        )
    
    def __repr__(self):
        return f"Message(type={self.type.value}, player_id={self.player_id}, data={self.data})"


# 消息构建辅助函数
def create_join_request(player_name: str) -> Message:
    """创建加入请求消息"""
    return Message(
        MessageType.JOIN_REQUEST,
        {"player_name": player_name}
    )


def create_join_response(success: bool, player_id: int = None, error: str = None) -> Message:
    """创建加入响应消息"""
    return Message(
        MessageType.JOIN_RESPONSE,
        {
            "success": success,
            "player_id": player_id,
            "error": error
        }
    )


def create_player_input(player_id: int, inputs: Dict[str, Any]) -> Message:
    """创建玩家输入消息"""
    return Message(
        MessageType.PLAYER_INPUT,
        inputs,
        player_id=player_id
    )


def create_game_state(state: Dict[str, Any]) -> Message:
    """创建游戏状态消息"""
    return Message(
        MessageType.GAME_STATE,
        state
    )


def create_game_start() -> Message:
    """创建游戏开始消息"""
    return Message(MessageType.GAME_START)


def create_game_end(winner_id: int = None) -> Message:
    """创建游戏结束消息"""
    return Message(
        MessageType.GAME_END,
        {"winner_id": winner_id}
    )


def create_disconnect(player_id: int) -> Message:
    """创建断开连接消息"""
    return Message(
        MessageType.DISCONNECT,
        {},
        player_id=player_id
    )


def create_ping() -> Message:
    """创建心跳包"""
    return Message(MessageType.PING)


def create_pong() -> Message:
    """创建心跳响应"""
    return Message(MessageType.PONG)


def create_lobby_update(players: list) -> Message:
    """创建大厅更新消息"""
    return Message(
        MessageType.LOBBY_UPDATE,
        {"players": players}
    )


def create_select_slot(slot_id: int) -> Message:
    """创建选择空位消息"""
    return Message(
        MessageType.SELECT_SLOT,
        {"slot_id": slot_id}
    )


def create_fighting_input(player_id: int, inputs: Dict[str, Any]) -> Message:
    """创建格斗游戏输入消息"""
    return Message(
        MessageType.PLAYER_INPUT,
        inputs,
        player_id=player_id
    )

