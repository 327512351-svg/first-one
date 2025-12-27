"""
技能树界面 - DNF风格
显示和分配技能点
"""
import pygame  # type: ignore
from engine.config import *
from engine.skill import SkillTree, Skill


class SkillTreeNode:
    """技能树节点"""
    
    def __init__(self, skill_name: str, x: int, y: int, prerequisites: list = None):
        """
        初始化技能树节点
        :param skill_name: 技能名称
        :param x: X坐标（相对位置）
        :param y: Y坐标（相对位置）
        :param prerequisites: 前置技能列表
        """
        self.skill_name = skill_name
        self.x = x
        self.y = y
        self.prerequisites = prerequisites or []
        self.unlocked = False


class SkillTreeUI:
    """技能树界面类"""
    
    def __init__(self, screen: pygame.Surface):
        """
        初始化技能树界面
        :param screen: 屏幕Surface
        """
        self.screen = screen
        self.visible = False
        
        try:
            from ui.font_utils import get_font
            self.font_title = get_font(36)
            self.font_skill = get_font(20)
            self.font_desc = get_font(16)
        except:
            self.font_title = pygame.font.Font(None, 36)
            self.font_skill = pygame.font.Font(None, 20)
            self.font_desc = pygame.font.Font(None, 16)
    
    def draw(self, skill_tree: SkillTree, player):
        """绘制技能树界面"""
        if not self.visible:
            return
        
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 220))
        self.screen.blit(overlay, (0, 0))
        
        # 标题
        title = self.font_title.render("技能树", True, WHITE)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 50))
        self.screen.blit(title, title_rect)
        
        # 技能点显示
        points_text = self.font_skill.render(f"技能点: {skill_tree.skill_points}", True, YELLOW)
        self.screen.blit(points_text, (50, 100))
        
        # 绘制技能列表
        y_start = 150
        skill_list = list(skill_tree.skills.values())
        
        for i, skill in enumerate(skill_list[:10]):  # 只显示前10个技能
            y_pos = y_start + i * 60
            
            # 技能框
            skill_rect = pygame.Rect(50, y_pos, SCREEN_WIDTH - 100, 50)
            
            # 根据解锁状态选择颜色
            if skill.unlocked:
                bg_color = (50, 50, 50)
                text_color = WHITE
            else:
                bg_color = (30, 30, 30)
                text_color = GRAY
            
            pygame.draw.rect(self.screen, bg_color, skill_rect)
            pygame.draw.rect(self.screen, text_color, skill_rect, 2)
            
            # 技能名称和等级
            name_text = self.font_skill.render(f"{skill.name} (Lv.{skill.level}/{skill.max_level})", True, text_color)
            self.screen.blit(name_text, (skill_rect.x + 10, skill_rect.y + 5))
            
            # 技能描述
            desc_text = self.font_desc.render(skill.description, True, GRAY)
            self.screen.blit(desc_text, (skill_rect.x + 10, skill_rect.y + 25))
            
            # 解锁/升级按钮
            if not skill.unlocked:
                if skill_tree.skill_points > 0:
                    unlock_text = self.font_desc.render("[U] 解锁", True, GREEN)
                    self.screen.blit(unlock_text, (skill_rect.right - 100, skill_rect.y + 15))
            else:
                if skill.level < skill.max_level and skill_tree.skill_points > 0:
                    upgrade_text = self.font_desc.render("[U] 升级", True, YELLOW)
                    self.screen.blit(upgrade_text, (skill_rect.right - 100, skill_rect.y + 15))
        
        # 提示
        hint_text = self.font_desc.render("按T关闭技能树 | U解锁/升级技能", True, GRAY)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 30))
        self.screen.blit(hint_text, hint_rect)
    
    def handle_input(self, key, skill_tree: SkillTree) -> bool:
        """
        处理输入
        :param key: 按键
        :param skill_tree: 技能树
        :return: 是否关闭界面
        """
        if key == pygame.K_t:
            self.visible = False
            return True
        elif key == pygame.K_u:
            # 解锁/升级第一个可用技能（简化处理）
            for skill_name, skill in skill_tree.skills.items():
                if not skill.unlocked and skill_tree.skill_points > 0:
                    if skill_tree.unlock_skill(skill_name):
                        return False
                elif skill.unlocked and skill.level < skill.max_level and skill_tree.skill_points > 0:
                    if skill_tree.upgrade_skill(skill_name):
                        return False
        return False
    
    def toggle(self):
        """切换显示/隐藏"""
        self.visible = not self.visible

