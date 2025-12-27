"""
字体工具 - 处理中文字体加载
"""
import pygame  # type: ignore
import sys
import os


def get_chinese_font(size):
    """
    获取支持中文的字体
    :param size: 字体大小
    :return: pygame.Font对象
    """
    # 尝试加载的中文字体列表（按优先级排序）
    font_paths = []
    
    # macOS系统字体
    if sys.platform == 'darwin':
        font_paths = [
            '/System/Library/Fonts/PingFang.ttc',  # 苹方
            '/System/Library/Fonts/STHeiti Light.ttc',  # 黑体
            '/System/Library/Fonts/STSong.ttc',  # 宋体
            '/Library/Fonts/Arial Unicode.ttf',  # Arial Unicode
            '/System/Library/Fonts/Supplemental/Songti.ttc',  # 宋体补充
        ]
    
    # Windows系统字体
    elif sys.platform == 'win32':
        font_paths = [
            'C:/Windows/Fonts/msyh.ttc',  # 微软雅黑
            'C:/Windows/Fonts/simsun.ttc',  # 宋体
            'C:/Windows/Fonts/simhei.ttf',  # 黑体
            'C:/Windows/Fonts/simkai.ttf',  # 楷体
        ]
    
    # Linux系统字体
    elif sys.platform.startswith('linux'):
        font_paths = [
            '/usr/share/fonts/truetype/wqy/wqy-microhei.ttc',  # 文泉驿微米黑
            '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',  # 文泉驿正黑
            '/usr/share/fonts/truetype/arphic/uming.ttc',  # AR PL UMing
            '/usr/share/fonts/truetype/arphic/ukai.ttc',  # AR PL UKai
        ]
    
    # 尝试加载字体文件
    for font_path in font_paths:
        if os.path.exists(font_path):
            try:
                return pygame.font.Font(font_path, size)
            except:
                continue
    
    # 尝试使用pygame的系统字体（可能支持中文）
    try:
        # 尝试使用系统默认字体
        if sys.platform == 'darwin':
            return pygame.font.SysFont('PingFang SC', size)
        elif sys.platform == 'win32':
            return pygame.font.SysFont('Microsoft YaHei', size)
        elif sys.platform.startswith('linux'):
            return pygame.font.SysFont('WenQuanYi Micro Hei', size)
    except:
        pass
    
    # 最后尝试使用pygame的默认字体（可能不支持中文，但至少不会崩溃）
    try:
        return pygame.font.Font(None, size)
    except:
        # 如果都失败了，返回一个基本的字体
        return pygame.font.Font(pygame.font.get_default_font(), size)


def get_font(size, bold=False):
    """
    获取字体（简化接口）
    :param size: 字体大小
    :param bold: 是否粗体
    :return: pygame.Font对象
    """
    font = get_chinese_font(size)
    if bold and hasattr(font, 'set_bold'):
        font.set_bold(True)
    return font

