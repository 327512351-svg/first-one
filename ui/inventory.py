"""
背包界面 - DNF风格
显示和管理装备
"""
import pygame  # type: ignore
from engine.config import *
from engine.equipment import EquipmentManager, Equipment, EquipmentType


class InventoryUI:
    """背包界面类"""
    
    def __init__(self, screen: pygame.Surface):
        """
        初始化背包界面
        :param screen: 屏幕Surface
        """
        self.screen = screen
        self.visible = False
        self.selected_item_index = 0
        
        try:
            from ui.font_utils import get_font
            self.font_title = get_font(36)
            self.font_item = get_font(20)
            self.font_desc = get_font(16)
        except:
            self.font_title = pygame.font.Font(None, 36)
            self.font_item = pygame.font.Font(None, 20)
            self.font_desc = pygame.font.Font(None, 16)
    
    def draw(self, equipment_manager: EquipmentManager):
        """绘制背包界面"""
        if not self.visible:
            return
        
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        self.screen.blit(overlay, (0, 0))
        
        # 标题
        title = self.font_title.render("背包", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 50))
        self.screen.blit(title, title_rect)
        
        # 已装备显示（左侧）
        self._draw_equipped(equipment_manager)
        
        # 背包物品显示（右侧）
        self._draw_inventory(equipment_manager)
        
        # 提示
        hint_text = self.font_desc.render("按I关闭背包 | 点击物品装备/卸下", True, GRAY)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        self.screen.blit(hint_text, hint_rect)
    
    def _draw_equipped(self, equipment_manager: EquipmentManager):
        """绘制已装备区域"""
        # 标题
        equipped_title = self.font_item.render("已装备", True, YELLOW)
        self.screen.blit(equipped_title, (50, 100))
        
        # 装备槽位
        slot_y = 140
        slot_height = 80
        
        for i, (eq_type, equipment) in enumerate(equipment_manager.equipped.items()):
            slot_rect = pygame.Rect(50, slot_y + i * (slot_height + 10), 300, slot_height)
            
            # 槽位背景
            pygame.draw.rect(self.screen, (40, 40, 40), slot_rect)
            pygame.draw.rect(self.screen, WHITE, slot_rect, 2)
            
            # 槽位类型
            type_text = self.font_desc.render(eq_type.upper(), True, GRAY)
            self.screen.blit(type_text, (slot_rect.x + 10, slot_rect.y + 5))
            
            # 装备信息
            if equipment:
                name_text = self.font_item.render(equipment.name, True, equipment.get_color())
                self.screen.blit(name_text, (slot_rect.x + 10, slot_rect.y + 25))
                
                # 属性
                stats_text = self.font_desc.render(
                    f"STR+{equipment.strength} INT+{equipment.intelligence} ATK+{equipment.attack}",
                    True, WHITE
                )
                self.screen.blit(stats_text, (slot_rect.x + 10, slot_rect.y + 50))
            else:
                empty_text = self.font_desc.render("未装备", True, GRAY)
                self.screen.blit(empty_text, (slot_rect.x + 10, slot_rect.y + 30))
    
    def _draw_inventory(self, equipment_manager: EquipmentManager):
        """绘制背包区域"""
        # 标题
        inv_title = self.font_item.render(f"背包 ({len(equipment_manager.inventory.items)}/{equipment_manager.inventory.capacity})", 
                                         True, YELLOW)
        self.screen.blit(inv_title, (400, 100))
        
        # 物品网格
        grid_x = 400
        grid_y = 140
        item_width = 150
        item_height = 100
        items_per_row = 5
        row_spacing = 10
        
        items = equipment_manager.inventory.items
        
        for i, item in enumerate(items[:15]):  # 最多显示15个物品
            row = i // items_per_row
            col = i % items_per_row
            
            item_x = grid_x + col * (item_width + row_spacing)
            item_y = grid_y + row * (item_height + row_spacing)
            
            item_rect = pygame.Rect(item_x, item_y, item_width, item_height)
            
            # 选中高亮
            if i == self.selected_item_index:
                pygame.draw.rect(self.screen, YELLOW, item_rect, 3)
            else:
                pygame.draw.rect(self.screen, item.get_color(), item_rect, 2)
            
            # 物品背景
            pygame.draw.rect(self.screen, (30, 30, 30), item_rect)
            
            # 物品名称
            name_text = self.font_desc.render(item.name[:8], True, item.get_color())
            self.screen.blit(name_text, (item_rect.x + 5, item_rect.y + 5))
            
            # 物品类型
            type_text = self.font_desc.render(item.equipment_type, True, GRAY)
            self.screen.blit(type_text, (item_rect.x + 5, item_rect.y + 25))
            
            # 等级
            level_text = self.font_desc.render(f"Lv.{item.level}", True, WHITE)
            self.screen.blit(level_text, (item_rect.x + 5, item_rect.y + 45))
    
    def handle_input(self, key, equipment_manager: EquipmentManager) -> bool:
        """
        处理输入
        :param key: 按键
        :param equipment_manager: 装备管理器
        :return: 是否关闭界面
        """
        if key == pygame.K_i:
            self.visible = False
            return True
        elif key == pygame.K_e:
            # 装备选中的物品
            items = equipment_manager.inventory.items
            if 0 <= self.selected_item_index < len(items):
                item = items[self.selected_item_index]
                equipment_manager.equip(item)
        elif key == pygame.K_LEFT or key == pygame.K_RIGHT:
            # 切换选中物品
            items_per_row = 5
            if key == pygame.K_LEFT:
                self.selected_item_index = max(0, self.selected_item_index - 1)
            else:
                max_items = len(equipment_manager.inventory.items)
                self.selected_item_index = min(max_items - 1, self.selected_item_index + 1)
        elif key == pygame.K_UP or key == pygame.K_DOWN:
            # 上下切换
            items_per_row = 5
            if key == pygame.K_UP:
                self.selected_item_index = max(0, self.selected_item_index - items_per_row)
            else:
                max_items = len(equipment_manager.inventory.items)
                self.selected_item_index = min(max_items - 1, self.selected_item_index + items_per_row)
        
        return False
    
    def toggle(self):
        """切换显示/隐藏"""
        self.visible = not self.visible

