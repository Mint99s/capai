# -*- coding: utf-8 -*-
"""
按钮类
"""

import pygame
from config import (
    BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_RADIUS,
    FONT_SIZE_MEDIUM, WHITE, BLACK, GRAY, LIGHT_GRAY
)


class Button:
    """
    按钮类
    """
    
    def __init__(self, x, y, text, width=BUTTON_WIDTH, height=BUTTON_HEIGHT, 
                 color=None, hover_color=None, text_color=WHITE, 
                 font_size=FONT_SIZE_MEDIUM, image=None, callback=None):
        """
        初始化按钮
        
        参数:
            x: 按钮X坐标
            y: 按钮Y坐标
            text: 按钮文本
            width: 按钮宽度
            height: 按钮高度
            color: 按钮颜色
            hover_color: 悬停颜色
            text_color: 文本颜色
            font_size: 字体大小
            image: 按钮图片 (可选)
            callback: 点击回调函数
        """
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.text = text
        self.color = color if color else (80, 120, 180)
        self.hover_color = hover_color if hover_color else (100, 150, 200)
        self.text_color = text_color
        self.font_size = font_size
        self.image = image
        self.callback = callback
        
        # 状态
        self.is_hovered = False
        self.is_clicked = False
        self.is_enabled = True
        
        # 碰撞矩形
        self.rect = pygame.Rect(x, y, width, height)
        
        # 字体
        self.font = None
        self._init_font()
    
    def _init_font(self):
        """
        初始化字体
        """
        try:
            # 尝试使用中文字体
            font_paths = [
                "C:/Windows/Fonts/msyh.ttc",  # 微软雅黑
                "C:/Windows/Fonts/simhei.ttf",  # 黑体
                "C:/Windows/Fonts/simsun.ttc",  # 宋体
            ]
            for fp in font_paths:
                try:
                    self.font = pygame.font.Font(fp, self.font_size)
                    break
                except:
                    continue
        except:
            pass
        
        # 如果没有找到中文字体，使用默认字体
        if self.font is None:
            self.font = pygame.font.Font(None, self.font_size)
    
    def set_position(self, x, y):
        """
        设置按钮位置
        """
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x, y, self.width, self.height)
    
    def set_size(self, width, height):
        """
        设置按钮大小
        """
        self.width = width
        self.height = height
        self.rect = pygame.Rect(self.x, self.y, width, height)
    
    def update(self, mouse_pos):
        """
        更新按钮状态
        
        参数:
            mouse_pos: 鼠标位置
        """
        if not self.is_enabled:
            self.is_hovered = False
            return
        
        # 检查是否悬停
        self.is_hovered = self.rect.collidepoint(mouse_pos)
    
    def handle_click(self, mouse_pos):
        """
        处理点击事件
        
        参数:
            mouse_pos: 鼠标位置
            
        返回:
            是否被点击
        """
        if not self.is_enabled:
            return False
        
        if self.rect.collidepoint(mouse_pos):
            self.is_clicked = True
            if self.callback:
                self.callback()
            return True
        return False
    
    def draw(self, surface):
        """
        绘制按钮
        
        参数:
            surface: 绘制表面
        """
        # 选择颜色
        if not self.is_enabled:
            color = GRAY
        elif self.is_hovered:
            color = self.hover_color
        else:
            color = self.color
        
        # 绘制按钮
        if self.image:
            # 使用图片
            scaled_image = pygame.transform.scale(self.image, (self.width, self.height))
            surface.blit(scaled_image, (self.x, self.y))
        else:
            # 绘制圆角矩形
            pygame.draw.rect(surface, color, self.rect, border_radius=BUTTON_RADIUS)
            
            # 绘制边框
            pygame.draw.rect(surface, (50, 80, 140), self.rect, 2, border_radius=BUTTON_RADIUS)
            
            # 高光效果
            if self.is_hovered and self.is_enabled:
                highlight_rect = pygame.Rect(
                    self.x + 3, self.y + 3, 
                    self.width - 6, self.height // 2
                )
                highlight_surface = pygame.Surface((self.width - 6, self.height // 2), pygame.SRCALPHA)
                highlight_surface.fill((120, 180, 220, 100))
                surface.blit(highlight_surface, (self.x + 3, self.y + 3))
        
        # 绘制文本
        if self.text:
            text_surface = self.font.render(self.text, True, self.text_color)
            text_rect = text_surface.get_rect(center=self.rect.center)
            surface.blit(text_surface, text_rect)
    
    def enable(self):
        """
        启用按钮
        """
        self.is_enabled = True
    
    def disable(self):
        """
        禁用按钮
        """
        self.is_enabled = False
        self.is_hovered = False
        self.is_clicked = False
    
    def is_hovered_state(self):
        """
        获取悬停状态
        """
        return self.is_hovered
    
    def is_clicked_state(self):
        """
        获取点击状态
        """
        return self.is_clicked
    
    def reset_clicked(self):
        """
        重置点击状态
        """
        self.is_clicked = False
