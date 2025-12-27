"""
IP地址输入界面
"""
import pygame  # type: ignore
from engine.config import *
from ui.font_utils import get_font
from network.discovery import ServerDiscovery


class IPInput:
    """IP地址输入类"""
    
    def __init__(self, screen: pygame.Surface):
        self.screen = screen
        self.ip_address = ""
        self.active = True
        self.font_title = get_font(48)
        self.font_input = get_font(36)
        self.font_hint = get_font(24)
        self.font_small = get_font(20)
        self.cursor_blink = 0
        
        # 服务器发现相关
        self.discovered_servers = []
        self.selected_server_index = -1
        self.showing_servers = False
        self.discovery_complete = False
    
    def discover_servers(self):
        """发现服务器"""
        discovery = ServerDiscovery()
        self.discovered_servers = discovery.start_discovery(timeout=2.0)
        self.showing_servers = len(self.discovered_servers) > 0
        self.discovery_complete = True
    
    def draw(self):
        """绘制输入界面"""
        self.screen.fill((20, 20, 40))
        
        # 标题
        title_text = self.font_title.render("输入服务器IP地址", True, WHITE)
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, 120))
        self.screen.blit(title_text, title_rect)
        
        # 如果发现了服务器，显示列表
        if self.discovery_complete and self.discovered_servers:
            y = 180
            hint = self.font_hint.render("发现的服务器（方向键选择，回车连接）:", True, YELLOW)
            hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, y))
            self.screen.blit(hint, hint_rect)
            y += 40
            
            # 显示服务器列表
            list_x = SCREEN_WIDTH // 2 - 300
            max_servers = min(4, len(self.discovered_servers))  # 最多显示4个
            
            for i in range(max_servers):
                server = self.discovered_servers[i]
                color = YELLOW if i == self.selected_server_index else WHITE
                
                # 服务器信息
                server_text = f"{server['name']} ({server['ip']})"
                players_text = f"{server['players']}/{server['max_players']}人"
                
                # 背景框
                box_rect = pygame.Rect(list_x, y, 600, 35)
                if i == self.selected_server_index:
                    pygame.draw.rect(self.screen, (60, 60, 80), box_rect)
                    pygame.draw.rect(self.screen, YELLOW, box_rect, 2)
                else:
                    pygame.draw.rect(self.screen, (40, 40, 60), box_rect)
                    pygame.draw.rect(self.screen, WHITE, box_rect, 1)
                
                # 文本
                text_surface = self.font_hint.render(server_text, True, color)
                self.screen.blit(text_surface, (list_x + 10, y + 5))
                
                players_surface = self.font_small.render(players_text, True, GREEN)
                self.screen.blit(players_surface, (list_x + 500, y + 8))
                
                y += 40
            
            # 分隔线
            y += 20
            pygame.draw.line(self.screen, GRAY, 
                           (SCREEN_WIDTH // 2 - 300, y), 
                           (SCREEN_WIDTH // 2 + 300, y), 2)
            y += 30
        
        # 输入框
        input_y = y + 20 if (self.discovery_complete and self.discovered_servers) else SCREEN_HEIGHT // 2
        input_width = 500
        input_height = 60
        input_x = (SCREEN_WIDTH - input_width) // 2
        
        # 输入框背景
        input_rect = pygame.Rect(input_x, input_y, input_width, input_height)
        pygame.draw.rect(self.screen, (40, 40, 60), input_rect)
        pygame.draw.rect(self.screen, YELLOW if self.active else WHITE, input_rect, 3)
        
        # 输入文本
        display_text = self.ip_address if self.ip_address else "localhost"
        
        # 光标闪烁效果
        self.cursor_blink += 1
        if self.active and self.cursor_blink % 60 < 30:
            display_text += "|"
        
        text_surface = self.font_input.render(display_text, True, WHITE)
        text_rect = text_surface.get_rect(center=input_rect.center)
        self.screen.blit(text_surface, text_rect)
        
        # 提示
        hint_y = input_y + 80
        if self.discovery_complete and self.discovered_servers:
            hint_text = self.font_hint.render("或手动输入IP地址，按回车确认，ESC取消", True, GRAY)
        else:
            hint_text = self.font_hint.render("按回车确认，ESC取消", True, GRAY)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, hint_y))
        self.screen.blit(hint_text, hint_rect)
        
        # 默认提示
        default_hint = self.font_hint.render("留空则使用 localhost（仅本地测试）", True, (128, 128, 128))
        default_rect = default_hint.get_rect(center=(SCREEN_WIDTH // 2, hint_y + 30))
        self.screen.blit(default_hint, default_rect)
        
        # 示例IP
        example_hint = self.font_hint.render("示例: 192.168.1.100", True, (100, 100, 100))
        example_rect = example_hint.get_rect(center=(SCREEN_WIDTH // 2, hint_y + 60))
        self.screen.blit(example_hint, example_rect)
    
    def handle_event(self, event: pygame.event.Event) -> str:
        """
        处理事件
        :return: "confirm" 确认, "cancel" 取消, None 继续输入
        """
        if event.type == pygame.KEYDOWN:
            # 如果显示了服务器列表，先处理列表选择
            if self.showing_servers and self.discovered_servers:
                if event.key == pygame.K_UP:
                    self.selected_server_index = max(-1, self.selected_server_index - 1)
                    # 如果选择了服务器，自动填入IP
                    if self.selected_server_index >= 0:
                        self.ip_address = self.discovered_servers[self.selected_server_index]['ip']
                    return None
                elif event.key == pygame.K_DOWN:
                    self.selected_server_index = min(len(self.discovered_servers) - 1, self.selected_server_index + 1)
                    # 如果选择了服务器，自动填入IP
                    if self.selected_server_index >= 0:
                        self.ip_address = self.discovered_servers[self.selected_server_index]['ip']
                    return None
                elif event.key == pygame.K_RETURN and self.selected_server_index >= 0:
                    # 选择了服务器列表中的项，直接确认
                    self.ip_address = self.discovered_servers[self.selected_server_index]['ip']
                    return "confirm"
            
            # 常规输入处理
            if event.key == pygame.K_RETURN:
                return "confirm"
            elif event.key == pygame.K_ESCAPE:
                return "cancel"
            elif event.key == pygame.K_BACKSPACE:
                self.ip_address = self.ip_address[:-1]
                self.selected_server_index = -1  # 清除选择
            elif event.unicode.isprintable():
                # 只允许输入数字、点、冒号和字母（支持IPv4和IPv6格式）
                char = event.unicode
                if char.isdigit() or char == '.' or char == ':' or char.isalpha() or char == '-':
                    if len(self.ip_address) < 40:  # 限制长度
                        self.ip_address += char
                        self.selected_server_index = -1  # 清除选择
        return None
    
    def get_ip(self) -> str:
        """获取输入的IP地址"""
        ip = self.ip_address.strip()
        return ip if ip else "localhost"

