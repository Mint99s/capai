# -*- coding: utf-8 -*-
"""
菜单类
"""

import pygame
import os
from .button import Button
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, 
    FONT_SIZE_TITLE, FONT_SIZE_LARGE, FONT_SIZE_MEDIUM,
    WHITE, BLACK, GRAY, YELLOW
)


class Menu:
    """
    菜单基类
    """
    
    def __init__(self, screen, game_manager):
        """
        初始化菜单
        
        参数:
            screen: 游戏屏幕
            game_manager: 游戏管理器
        """
        self.screen = screen
        self.game_manager = game_manager
        self.buttons = []
        self.fonts = {}
        self.background = None
        
        self._init_fonts()
        self._init_buttons()
    
    def _init_fonts(self):
        """
        初始化字体
        """
        font_sizes = {
            'title': FONT_SIZE_TITLE,
            'large': FONT_SIZE_LARGE,
            'medium': FONT_SIZE_MEDIUM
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
    
    def _init_buttons(self):
        """
        初始化按钮（子类重写）
        """
        pass
    
    def update(self, mouse_pos):
        """
        更新菜单状态
        
        参数:
            mouse_pos: 鼠标位置
        """
        for button in self.buttons:
            button.update(mouse_pos)
    
    def handle_click(self, mouse_pos):
        """
        处理点击事件
        
        参数:
            mouse_pos: 鼠标位置
            
        返回:
            是否有按钮被点击
        """
        clicked = False
        for button in self.buttons:
            if button.handle_click(mouse_pos):
                clicked = True
        return clicked
    
    def draw(self):
        """
        绘制菜单
        """
        # 绘制背景
        if self.background:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill((30, 40, 60))
        
        # 绘制按钮
        for button in self.buttons:
            button.draw(self.screen)


class MainMenu(Menu):
    """
    主菜单类
    """
    
    def __init__(self, screen, game_manager):
        """
        初始化主菜单
        """
        super().__init__(screen, game_manager)
        
        # 加载背景
        self._load_background()
    
    def _load_background(self):
        """
        加载背景图片
        """
        try:
            background_path = os.path.join('assets', 'menu_background.png')
            if os.path.exists(background_path):
                self.background = pygame.image.load(background_path).convert()
                self.background = pygame.transform.scale(self.background, 
                                                          (SCREEN_WIDTH, SCREEN_HEIGHT))
        except:
            self.background = None
    
    def _init_buttons(self):
        """
        初始化主菜单按钮
        """
        center_x = SCREEN_WIDTH // 2
        start_y = 300
        button_spacing = 80
        
        # 开始游戏按钮
        self.buttons.append(Button(
            x=center_x - 100,
            y=start_y,
            text="开始游戏",
            callback=self._start_game
        ))
        
        # 游戏说明按钮
        self.buttons.append(Button(
            x=center_x - 100,
            y=start_y + button_spacing,
            text="游戏说明",
            callback=self._show_help
        ))
        
        # 退出游戏按钮
        self.buttons.append(Button(
            x=center_x - 100,
            y=start_y + 2 * button_spacing,
            text="退出游戏",
            callback=self._quit_game
        ))
    
    def _start_game(self):
        """
        开始游戏
        """
        self.game_manager.start_new_game()
    
    def _show_help(self):
        """
        显示帮助
        """
        self.game_manager.show_help()
    
    def _quit_game(self):
        """
        退出游戏
        """
        pygame.quit()
        import sys
        sys.exit()
    
    def draw(self):
        """
        绘制主菜单
        """
        super().draw()
        
        # 绘制标题
        title_text = "简化卡牌对战游戏"
        title_surface = self.fonts['title'].render(title_text, True, YELLOW)
        title_rect = title_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=100)
        self.screen.blit(title_surface, title_rect)
        
        # 绘制副标题
        subtitle_text = "参考游戏王的卡牌对战体验"
        subtitle_surface = self.fonts['medium'].render(subtitle_text, True, WHITE)
        subtitle_rect = subtitle_surface.get_rect(centerx=SCREEN_WIDTH // 2, 
                                                    y=title_rect.bottom + 20)
        self.screen.blit(subtitle_surface, subtitle_rect)


class GameOverMenu(Menu):
    """
    游戏结束菜单
    """
    
    def __init__(self, screen, game_manager, is_victory):
        """
        初始化游戏结束菜单
        
        参数:
            is_victory: 是否胜利
        """
        self.is_victory = is_victory
        super().__init__(screen, game_manager)
    
    def _init_buttons(self):
        """
        初始化游戏结束菜单按钮
        """
        center_x = SCREEN_WIDTH // 2
        start_y = 400
        button_spacing = 80
        
        # 再来一局按钮
        self.buttons.append(Button(
            x=center_x - 100,
            y=start_y,
            text="再来一局",
            callback=self._play_again
        ))
        
        # 返回主菜单按钮
        self.buttons.append(Button(
            x=center_x - 100,
            y=start_y + button_spacing,
            text="返回主菜单",
            callback=self._return_to_menu
        ))
    
    def _play_again(self):
        """
        再来一局
        """
        self.game_manager.start_new_game()
    
    def _return_to_menu(self):
        """
        返回主菜单
        """
        self.game_manager.go_to_menu()
    
    def draw(self):
        """
        绘制游戏结束菜单
        """
        # 半透明背景
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        # 绘制结果文字
        if self.is_victory:
            result_text = "胜利！"
            result_color = (255, 215, 0)  # 金色
        else:
            result_text = "失败！"
            result_color = (200, 50, 50)  # 红色
        
        result_surface = self.fonts['title'].render(result_text, True, result_color)
        result_rect = result_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=200)
        self.screen.blit(result_surface, result_rect)
        
        # 绘制结算信息
        stats_text = "游戏结束"
        stats_surface = self.fonts['large'].render(stats_text, True, WHITE)
        stats_rect = stats_surface.get_rect(centerx=SCREEN_WIDTH // 2, 
                                             y=result_rect.bottom + 30)
        self.screen.blit(stats_surface, stats_rect)
        
        # 绘制按钮
        for button in self.buttons:
            button.draw(self.screen)


class HelpMenu(Menu):
    """
    帮助菜单类
    """
    
    def __init__(self, screen, game_manager):
        """
        初始化帮助菜单
        """
        # 帮助文本内容
        self.help_texts = [
            "【游戏说明】",
            "",
            "一、卡牌类型：",
            "  1. 怪兽卡 - 有攻击力和防御力，可进行攻击",
            "  2. 魔法卡 - 直接产生效果（伤害、治愈、抽牌等）",
            "  3. 陷阱卡 - 特定条件触发的效果",
            "",
            "二、属性克制：",
            "  火 → 风 → 地 → 水 → 火",
            "  光 ↔ 暗",
            "  克制方攻击力×1.5，被克制方×0.75",
            "",
            "三、操作说明：",
            "  - 点击手牌选择卡牌",
            "  - 点击「打出卡牌」使用选中的卡牌",
            "  - 点击场上怪兽选择攻击单位",
            "  - 点击「攻击」按钮进行攻击",
            "  - 点击敌方怪兽可直接攻击该怪兽",
            "  - 点击「结束回合」结束当前回合",
            "  - 按 ESC 键取消选择",
            "",
            "四、胜利条件：",
            "  - 将敌人的生命值降至0即可获胜",
            "  - 你的生命值降至0则失败",
        ]
        super().__init__(screen, game_manager)
    
    def _init_buttons(self):
        """
        初始化帮助菜单按钮
        """
        center_x = SCREEN_WIDTH // 2
        
        # 返回按钮
        self.buttons.append(Button(
            x=center_x - 100,
            y=SCREEN_HEIGHT - 100,
            text="返回主菜单",
            callback=self._return_to_menu
        ))
    
    def _return_to_menu(self):
        """
        返回主菜单
        """
        self.game_manager.go_to_menu()
    
    def draw(self):
        """
        绘制帮助菜单
        """
        # 绘制背景
        if self.background:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill((30, 40, 60))
        
        # 绘制标题
        title_text = "游戏帮助"
        title_surface = self.fonts['title'].render(title_text, True, YELLOW)
        title_rect = title_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=50)
        self.screen.blit(title_surface, title_rect)
        
        # 绘制帮助文本
        y = title_rect.bottom + 30
        line_height = self.fonts['medium'].get_height() + 5
        
        for line in self.help_texts:
            if line.startswith("【") or line.startswith("一、") or line.startswith("二、") or line.startswith("三、") or line.startswith("四、"):
                # 标题行使用不同颜色
                color = YELLOW
            else:
                color = WHITE
            
            text_surface = self.fonts['medium'].render(line, True, color)
            self.screen.blit(text_surface, (80, y))
            y += line_height
            
            # 防止超出屏幕
            if y > SCREEN_HEIGHT - 150:
                break
        
        # 绘制按钮
        for button in self.buttons:
            button.draw(self.screen)
