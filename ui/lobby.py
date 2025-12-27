"""
游戏大厅界面
"""
import pygame  # type: ignore
from engine.config import *
from ui.font_utils import get_font


class Lobby:
    """游戏大厅类"""
    
    def __init__(self, screen: pygame.Surface, is_host: bool = False):
        self.screen = screen
        self.is_host = is_host
        self.players = []  # [{"player_id": int, "player_name": str, "ready": bool, "occupied": bool}]
        self.local_player_id = None
        self.local_ready = False
        self.selected_slot = None  # 当前选中的空位
        
        self.font_title = get_font(64)
        self.font_player = get_font(36)
        self.font_small = get_font(24)
        
        # 空位选择回调
        self.on_select_slot = None
    
    def set_players(self, players: list, max_players: int = None):
        """设置玩家列表（包括空位）"""
        # 默认使用MAX_PLAYERS，但可以指定（格斗游戏使用MAX_FIGHTING_PLAYERS）
        if max_players is None:
            max_players = MAX_PLAYERS
        
        # 确保有足够的槽位
        self.players = players[:max_players] if len(players) >= max_players else players
        # 如果不足，补齐空位
        while len(self.players) < max_players:
            slot_id = len(self.players)
            self.players.append({
                "player_id": slot_id,
                "player_name": None,
                "ready": False,
                "occupied": False
            })
    
    def set_local_player_id(self, player_id: int):
        """设置本地玩家ID"""
        self.local_player_id = player_id
    
    def toggle_ready(self):
        """切换准备状态"""
        self.local_ready = not self.local_ready
        return self.local_ready
    
    def draw(self):
        """绘制大厅"""
        self.screen.fill((20, 20, 40))
        
        # 标题
        title_text = self.font_title.render("游戏大厅", True, WHITE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 100))
        self.screen.blit(title_text, title_rect)
        
        # 玩家列表
        start_y = 200
        spacing = 80
        
        for i, player in enumerate(self.players):
            y = start_y + i * spacing
            
            if player.get('occupied', False):
                # 已占用的槽位 - 显示玩家信息
                player_text = f"玩家 {player['player_id'] + 1}: {player.get('player_name', 'Player')}"
                if player.get('ready', False):
                    player_text += " [准备]"
                
                color = YELLOW if player['player_id'] == self.local_player_id else WHITE
                text = self.font_player.render(player_text, True, color)
                text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y))
                self.screen.blit(text, text_rect)
                
                # 准备状态指示器
                if player.get('ready', False):
                    indicator = pygame.Rect(text_rect.right + 20, text_rect.centery - 10, 20, 20)
                    pygame.draw.circle(self.screen, GREEN, indicator.center, 10)
            else:
                # 空位 - 显示可选择
                slot_id = player['player_id']
                is_selected = (self.selected_slot == slot_id)
                
                empty_text = f"空位 {slot_id + 1}"
                color = YELLOW if is_selected else GRAY
                text = self.font_player.render(empty_text, True, color)
                text_rect = text.get_rect(center=(SCREEN_WIDTH // 2, y))
                
                # 如果选中，添加背景框
                if is_selected:
                    bg_rect = text_rect.inflate(20, 10)
                    pygame.draw.rect(self.screen, (60, 60, 80), bg_rect)
                    pygame.draw.rect(self.screen, YELLOW, bg_rect, 2)
                
                self.screen.blit(text, text_rect)
        
        # 操作提示
        y = SCREEN_HEIGHT - 150
        
        if self.is_host:
            start_hint = self.font_small.render("按空格键开始游戏", True, YELLOW)
            start_rect = start_hint.get_rect(center=(SCREEN_WIDTH // 2, y))
            self.screen.blit(start_hint, start_rect)
            y += 30
        
        ready_hint = self.font_small.render("按R键准备/取消准备", True, WHITE)
        ready_rect = ready_hint.get_rect(center=(SCREEN_WIDTH // 2, y))
        self.screen.blit(ready_hint, ready_rect)
        y += 30
        
        # 空位选择提示
        if not self.is_host:
            slot_hint = self.font_small.render("方向键选择空位，回车确认", True, YELLOW)
            slot_rect = slot_hint.get_rect(center=(SCREEN_WIDTH // 2, y))
            self.screen.blit(slot_hint, slot_rect)
            y += 30
        
        back_hint = self.font_small.render("按ESC返回主菜单", True, GRAY)
        back_rect = back_hint.get_rect(center=(SCREEN_WIDTH // 2, y))
        self.screen.blit(back_hint, back_rect)
    
    def handle_event(self, event: pygame.event.Event) -> str:
        """
        处理事件
        :return: 操作类型 ("start", "ready", "back", "select_slot", None)
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                return "ready"
            elif event.key == pygame.K_SPACE and self.is_host:
                return "start"
            elif event.key == pygame.K_ESCAPE:
                return "back"
            elif not self.is_host:
                # 空位选择（仅客户端）
                if event.key == pygame.K_UP:
                    # 向上选择空位
                    empty_slots = [i for i, p in enumerate(self.players) if not p.get('occupied', False)]
                    if empty_slots:
                        if self.selected_slot is None:
                            self.selected_slot = empty_slots[0]
                        else:
                            current_idx = empty_slots.index(self.selected_slot) if self.selected_slot in empty_slots else 0
                            self.selected_slot = empty_slots[max(0, current_idx - 1)]
                    return None
                elif event.key == pygame.K_DOWN:
                    # 向下选择空位
                    empty_slots = [i for i, p in enumerate(self.players) if not p.get('occupied', False)]
                    if empty_slots:
                        if self.selected_slot is None:
                            self.selected_slot = empty_slots[0]
                        else:
                            current_idx = empty_slots.index(self.selected_slot) if self.selected_slot in empty_slots else 0
                            self.selected_slot = empty_slots[min(len(empty_slots) - 1, current_idx + 1)]
                    return None
                elif event.key == pygame.K_RETURN and self.selected_slot is not None:
                    # 确认选择空位
                    return "select_slot"
        return None

