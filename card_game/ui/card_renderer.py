# -*- coding: utf-8 -*-
"""
卡牌渲染器
"""

import pygame
from cards.card import Card, MonsterCard, SpellCard, TrapCard
from cards.card_types import get_attribute_color, get_attribute_name, get_card_type_name
from config import (
    CARD_WIDTH, CARD_HEIGHT, CARD_BORDER,
    FONT_SIZE_SMALL, FONT_SIZE_MEDIUM, WHITE, BLACK, GRAY
)


class CardRenderer:
    """
    卡牌渲染器类
    负责绘制卡牌的详细信息
    """
    
    def __init__(self):
        """
        初始化卡牌渲染器
        """
        self.fonts = {}
        self._init_fonts()
    
    def _init_fonts(self):
        """
        初始化字体
        """
        font_sizes = {
            'small': FONT_SIZE_SMALL,
            'medium': FONT_SIZE_MEDIUM,
            'large': 20
        }
        
        for name, size in font_sizes.items():
            try:
                # 尝试使用中文字体
                font_paths = [
                    "C:/Windows/Fonts/msyh.ttc",  # 微软雅黑
                    "C:/Windows/Fonts/simhei.ttf",  # 黑体
                    "C:/Windows/Fonts/simsun.ttc",  # 宋体
                ]
                font = None
                for fp in font_paths:
                    try:
                        font = pygame.font.Font(fp, size)
                        break
                    except:
                        continue
                
                if font is None:
                    font = pygame.font.Font(None, size)
                
                self.fonts[name] = font
            except:
                self.fonts[name] = pygame.font.Font(None, size)
    
    def render_card(self, surface, card, x, y, scale=1.0, selected=False):
        """
        渲染卡牌
        
        参数:
            surface: 绘制表面
            card: 卡牌对象
            x: X坐标
            y: Y坐标
            scale: 缩放比例
            selected: 是否被选中
        """
        width = int(CARD_WIDTH * scale)
        height = int(CARD_HEIGHT * scale)
        
        # 绘制基础矩形
        if isinstance(card, MonsterCard):
            base_color = (240, 220, 200)
            border_color = (200, 50, 50)
        elif isinstance(card, SpellCard):
            base_color = (200, 230, 240)
            border_color = (50, 150, 200)
        elif isinstance(card, TrapCard):
            base_color = (230, 200, 240)
            border_color = (150, 50, 200)
        else:
            base_color = (220, 220, 220)
            border_color = (150, 150, 150)
        
        # 绘制背景
        card_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, base_color, card_rect)
        
        # 绘制边框
        border_width = int(CARD_BORDER * scale)
        pygame.draw.rect(surface, border_color, card_rect, border_width)
        
        # 选中高亮
        if selected:
            highlight_rect = pygame.Rect(x - 3, y - 3, width + 6, height + 6)
            pygame.draw.rect(surface, (255, 255, 0), highlight_rect, 4)
        
        # 绘制卡牌内容
        self._draw_card_content(surface, card, x, y, width, height, scale)
    
    def _draw_card_content(self, surface, card, x, y, width, height, scale):
        """
        绘制卡牌内容（优化布局）
        """
        # 计算缩放后的坐标
        padding = int(8 * scale)
        inner_x = x + padding
        inner_y = y + padding
        inner_width = width - 2 * padding
        inner_height = height - 2 * padding
        
        current_y = inner_y
        
        # 绘制费用（左上角）
        cost_text = f"{card.cost}"
        cost_surface = self.fonts['medium'].render(cost_text, True, (100, 50, 150))
        cost_rect = cost_surface.get_rect(topleft=(inner_x, current_y))
        surface.blit(cost_surface, cost_rect)
        
        # 绘制卡牌类型（右上角）
        type_name = get_card_type_name(card.card_type)
        type_surface = self.fonts['small'].render(type_name, True, BLACK)
        type_rect = type_surface.get_rect(topright=(x + width - padding, current_y + 2))
        surface.blit(type_surface, type_rect)
        
        current_y = max(cost_rect.bottom, type_rect.bottom) + 3
        
        # 绘制卡牌名称（居中）
        name_font = self.fonts['small']
        name_text = card.name
        name_surface = name_font.render(name_text, True, BLACK)
        
        # 如果名称太长，缩小字体
        if name_surface.get_width() > inner_width:
            # 尝试截断名称
            while len(name_text) > 2 and name_font.render(name_text + "...", True, BLACK).get_width() > inner_width:
                name_text = name_text[:-1]
            if len(name_text) < len(card.name):
                name_text += "..."
            name_surface = name_font.render(name_text, True, BLACK)
        
        name_rect = name_surface.get_rect(centerx=x + width // 2, top=current_y)
        surface.blit(name_surface, name_rect)
        
        current_y = name_rect.bottom + 5
        
        # 绘制图标区域
        icon_height = int(55 * scale)
        icon_rect = pygame.Rect(inner_x, current_y, inner_width, icon_height)
        
        if isinstance(card, MonsterCard):
            # 怪兽卡 - 绘制属性和等级
            attr_color = get_attribute_color(card.attribute)
            pygame.draw.rect(surface, attr_color, icon_rect, 2)
            pygame.draw.rect(surface, attr_color + (30,), (icon_rect.x + 1, icon_rect.y + 1, 
                                                          icon_rect.width - 2, icon_rect.height - 2))
            
            # 属性名称（左）
            attr_name = get_attribute_name(card.attribute)
            attr_surface = self.fonts['small'].render(attr_name, True, attr_color)
            attr_rect = attr_surface.get_rect(topleft=(icon_rect.x + 5, icon_rect.y + 5))
            surface.blit(attr_surface, attr_rect)
            
            # 等级（右）
            level_text = f"Lv.{card.level}"
            level_surface = self.fonts['small'].render(level_text, True, BLACK)
            level_rect = level_surface.get_rect(topright=(icon_rect.right - 5, icon_rect.y + 5))
            surface.blit(level_surface, level_rect)
            
            # 攻击力/防御力（底部居中）
            atk_def_text = f"ATK:{card.attack} DEF:{card.defense}"
            atk_def_surface = self.fonts['small'].render(atk_def_text, True, BLACK)
            atk_def_rect = atk_def_surface.get_rect(centerx=icon_rect.centerx, bottom=icon_rect.bottom - 5)
            surface.blit(atk_def_surface, atk_def_rect)
            
        elif isinstance(card, SpellCard):
            # 魔法卡 - 绘制效果类型
            pygame.draw.rect(surface, (50, 150, 200), icon_rect, 2)
            pygame.draw.rect(surface, (50, 150, 200, 30), (icon_rect.x + 1, icon_rect.y + 1, 
                                                          icon_rect.width - 2, icon_rect.height - 2))
            
            effect_text = f"效果:{card.effect_type}"
            effect_surface = self.fonts['small'].render(effect_text, True, (30, 100, 150))
            effect_rect = effect_surface.get_rect(centerx=icon_rect.centerx, centery=icon_rect.centery)
            surface.blit(effect_surface, effect_rect)
            
        elif isinstance(card, TrapCard):
            # 陷阱卡 - 绘制触发条件
            pygame.draw.rect(surface, (150, 50, 200), icon_rect, 2)
            pygame.draw.rect(surface, (150, 50, 200, 30), (icon_rect.x + 1, icon_rect.y + 1, 
                                                          icon_rect.width - 2, icon_rect.height - 2))
            
            trigger_text = f"触发:{card.trigger_condition}"
            trigger_surface = self.fonts['small'].render(trigger_text, True, (100, 30, 150))
            trigger_rect = trigger_surface.get_rect(centerx=icon_rect.centerx, centery=icon_rect.centery)
            surface.blit(trigger_surface, trigger_rect)
        
        current_y = icon_rect.bottom + 3
        
        # 绘制描述区域
        desc_height = inner_height - (current_y - inner_y)
        if desc_height < 20:
            desc_height = 20
        
        desc_rect = pygame.Rect(inner_x, current_y, inner_width, desc_height)
        
        # 绘制边框
        pygame.draw.rect(surface, (180, 180, 180), desc_rect, 1)
        
        # 绘制描述文本（换行）
        if card.description:
            # 缩小内边距
            text_rect = pygame.Rect(desc_rect.x + 3, desc_rect.y + 2, 
                                    desc_rect.width - 6, desc_rect.height - 4)
            self._draw_wrapped_text(surface, card.description, text_rect, self.fonts['small'], BLACK)
    
    def _draw_wrapped_text(self, surface, text, rect, font, color):
        """
        绘制换行文本（支持中文）
        """
        if not text:
            return
        
        lines = []
        current_line = ""
        
        for char in text:
            test_line = current_line + char
            test_surface = font.render(test_line, True, color)
            
            if test_surface.get_width() <= rect.width - 10:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                current_line = char
        
        if current_line:
            lines.append(current_line)
        
        # 绘制文本行
        line_height = font.get_height()
        y = rect.top + 5
        for line in lines:
            if y + line_height > rect.bottom - 5:
                break
            text_surface = font.render(line, True, color)
            surface.blit(text_surface, (rect.left + 5, y))
            y += line_height
    
    def render_card_back(self, surface, x, y, scale=1.0):
        """
        渲染卡牌背面
        """
        width = int(CARD_WIDTH * scale)
        height = int(CARD_HEIGHT * scale)
        
        # 绘制深蓝色背景
        card_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, (50, 50, 100), card_rect)
        pygame.draw.rect(surface, (100, 100, 150), card_rect, int(CARD_BORDER * scale))
        
        # 绘制装饰图案
        padding = int(15 * scale)
        pattern_rect = pygame.Rect(x + padding, y + padding, 
                                    width - 2 * padding, height - 2 * padding)
        
        # 棋盘格图案
        cell_size = int(20 * scale)
        for i in range(pattern_rect.width // cell_size):
            for j in range(pattern_rect.height // cell_size):
                cell_x = pattern_rect.x + i * cell_size
                cell_y = pattern_rect.y + j * cell_size
                if (i + j) % 2 == 0:
                    pygame.draw.rect(surface, (70, 70, 120), 
                                    (cell_x, cell_y, cell_size, cell_size))
                else:
                    pygame.draw.rect(surface, (60, 60, 110), 
                                    (cell_x, cell_y, cell_size, cell_size))
    
    def render_mini_card(self, surface, card, x, y, scale=0.5):
        """
        渲染迷你卡牌（用于场上显示）
        """
        width = int(CARD_WIDTH * scale)
        height = int(CARD_HEIGHT * scale)
        
        # 简化绘制
        if isinstance(card, MonsterCard):
            color = get_attribute_color(card.attribute)
        else:
            color = (200, 200, 200)
        
        card_rect = pygame.Rect(x, y, width, height)
        pygame.draw.rect(surface, color, card_rect)
        pygame.draw.rect(surface, BLACK, card_rect, 2)
        
        # 只显示名称和攻击力（如果是怪兽卡）
        name_font = self.fonts['small']
        name_surface = name_font.render(card.name[:6], True, BLACK)
        name_rect = name_surface.get_rect(centerx=card_rect.centerx, top=y + 5)
        surface.blit(name_surface, name_rect)
        
        if isinstance(card, MonsterCard):
            atk_text = f"ATK:{card.attack}"
            atk_surface = name_font.render(atk_text, True, (150, 0, 0))
            atk_rect = atk_surface.get_rect(centerx=card_rect.centerx, bottom=y + height - 5)
            surface.blit(atk_surface, atk_rect)
            
            # 显示攻击状态
            if card.can_attack and not card.attacked_this_turn:
                pygame.draw.circle(surface, (0, 255, 0), 
                                   (x + width - 10, y + 10), 8)
