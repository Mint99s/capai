# -*- coding: utf-8 -*-
"""
简化卡牌对战游戏 - 主入口文件
"""

import pygame
import sys
from config import *
from game_state.game_manager import GameManager
from ui.menu import MainMenu


def main():
    """
    游戏主函数
    """
    # 初始化pygame
    pygame.init()
    
    # 创建屏幕
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(TITLE)
    
    # 创建时钟
    clock = pygame.time.Clock()
    
    # 创建游戏管理器
    game_manager = GameManager(screen)
    
    # 创建主菜单
    main_menu = MainMenu(screen, game_manager)
    
    # 游戏循环
    running = True
    while running:
        # 处理事件
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                game_manager.handle_click(event.pos)
            elif event.type == pygame.KEYDOWN:
                game_manager.handle_key_press(event.key)
        
        # 更新游戏状态
        game_manager.update()
        
        # 绘制游戏
        game_manager.draw()
        
        # 更新显示
        pygame.display.flip()
        
        # 控制帧率
        clock.tick(FPS)
    
    # 退出游戏
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
