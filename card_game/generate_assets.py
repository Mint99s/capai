# -*- coding: utf-8 -*-
"""
游戏素材生成脚本
使用PIL生成游戏所需的PNG图片
"""

from PIL import Image, ImageDraw, ImageFont
import os
import sys

# 添加当前目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import *


def create_gradient(size, start_color, end_color, direction='vertical'):
    """
    创建渐变背景
    """
    width, height = size
    image = Image.new('RGB', size)
    draw = ImageDraw.Draw(image)
    
    if direction == 'vertical':
        for y in range(height):
            ratio = y / height
            r = int(start_color[0] * (1 - ratio) + end_color[0] * ratio)
            g = int(start_color[1] * (1 - ratio) + end_color[1] * ratio)
            b = int(start_color[2] * (1 - ratio) + end_color[2] * ratio)
            draw.line([(0, y), (width, y)], fill=(r, g, b))
    else:
        for x in range(width):
            ratio = x / width
            r = int(start_color[0] * (1 - ratio) + end_color[0] * ratio)
            g = int(start_color[1] * (1 - ratio) + end_color[1] * ratio)
            b = int(start_color[2] * (1 - ratio) + end_color[2] * ratio)
            draw.line([(x, 0), (x, height)], fill=(r, g, b))
    
    return image


def create_background():
    """
    创建游戏背景图片
    """
    print("生成背景图片...")
    
    # 主背景
    background = create_gradient((SCREEN_WIDTH, SCREEN_HEIGHT), (20, 30, 50), (50, 70, 100), 'vertical')
    
    # 添加装饰性图案
    draw = ImageDraw.Draw(background)
    
    # 添加一些圆形装饰
    for i in range(20):
        x = (i * 137) % SCREEN_WIDTH
        y = (i * 89) % SCREEN_HEIGHT
        radius = 5 + (i * 3) % 10
        alpha = 30 + (i * 5) % 50
        draw.ellipse([x - radius, y - radius, x + radius, y + radius], 
                     fill=(100, 150, 200, alpha), outline=None)
    
    # 保存背景
    background.save(os.path.join('assets', 'background.png'))
    print("  背景图片已保存: assets/background.png")
    
    # 菜单背景
    menu_background = create_gradient((SCREEN_WIDTH, SCREEN_HEIGHT), (30, 20, 40), (60, 40, 80), 'vertical')
    menu_background.save(os.path.join('assets', 'menu_background.png'))
    print("  菜单背景已保存: assets/menu_background.png")


def create_card_templates():
    """
    创建卡牌模板
    """
    print("生成卡牌模板...")
    
    font_path = None
    try:
        # 尝试找到合适的字体
        font_paths = [
            "C:/Windows/Fonts/msyh.ttc",  # 微软雅黑
            "C:/Windows/Fonts/simhei.ttf",  # 黑体
            "C:/Windows/Fonts/simsun.ttc",  # 宋体
        ]
        for fp in font_paths:
            if os.path.exists(fp):
                font_path = fp
                break
    except:
        pass
    
    def draw_card_base(card_type):
        """
        绘制卡牌基础
        """
        # 创建卡牌图像
        card = Image.new('RGB', (CARD_WIDTH, CARD_HEIGHT), (255, 255, 255))
        draw = ImageDraw.Draw(card)
        
        # 绘制边框
        border_color = {
            'monster': (200, 50, 50),
            'spell': (50, 150, 200),
            'trap': (150, 50, 200)
        }.get(card_type, (150, 150, 150))
        
        # 绘制边框
        draw.rectangle([0, 0, CARD_WIDTH-1, CARD_HEIGHT-1], outline=border_color, width=CARD_BORDER)
        
        # 绘制内部区域
        inner_color = {
            'monster': (240, 220, 200),
            'spell': (200, 230, 240),
            'trap': (230, 200, 240)
        }.get(card_type, (220, 220, 220))
        
        draw.rectangle([CARD_BORDER, CARD_BORDER, 
                        CARD_WIDTH-CARD_BORDER-1, CARD_HEIGHT-CARD_BORDER-1], 
                       fill=inner_color)
        
        # 绘制卡牌类型标识
        type_text = {
            'monster': '怪兽',
            'spell': '魔法',
            'trap': '陷阱'
        }.get(card_type, '未知')
        
        try:
            if font_path:
                font = ImageFont.truetype(font_path, 14)
            else:
                font = ImageFont.load_default()
        except:
            font = ImageFont.load_default()
        
        # 获取文本大小
        bbox = draw.textbbox((0, 0), type_text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
        
        # 绘制类型文本
        text_x = (CARD_WIDTH - text_width) // 2
        text_y = CARD_BORDER + 5
        draw.text((text_x, text_y), type_text, fill=border_color, font=font)
        
        # 绘制卡牌图标区域
        icon_area_top = CARD_BORDER + 25
        icon_area_height = 80
        draw.rectangle([CARD_BORDER + 10, icon_area_top, 
                        CARD_WIDTH - CARD_BORDER - 10, icon_area_top + icon_area_height], 
                       outline=border_color, width=1)
        
        # 绘制简单的图标
        icon_center_x = CARD_WIDTH // 2
        icon_center_y = icon_area_top + icon_area_height // 2
        
        if card_type == 'monster':
            # 怪兽卡图标 - 简单的怪物形状
            draw.ellipse([icon_center_x - 20, icon_center_y - 25, 
                         icon_center_x + 20, icon_center_y + 15], 
                        fill=(180, 80, 80), outline=(100, 40, 40))
            # 眼睛
            draw.ellipse([icon_center_x - 10, icon_center_y - 15, 
                         icon_center_x - 5, icon_center_y - 10], 
                        fill=(255, 255, 255), outline=None)
            draw.ellipse([icon_center_x + 5, icon_center_y - 15, 
                         icon_center_x + 10, icon_center_y - 10], 
                        fill=(255, 255, 255), outline=None)
        elif card_type == 'spell':
            # 魔法卡图标 - 星星
            points = []
            for i in range(5):
                angle = i * 72 - 90
                x = icon_center_x + int(25 * (1 if i % 2 == 0 else 0.5) * 
                                        (angle >= 0 if 1 else -1))
                x = icon_center_x + int(25 * (1 if i % 2 == 0 else 0.5) * 
                                        (1 if (i * 72 - 90) >= 0 else -1))
                # 简化为五角星
                angle_rad = (i * 72 - 90) * 3.14159 / 180
                radius = 25 if i % 2 == 0 else 12
                x = icon_center_x + int(radius * (angle_rad >= 0 if 1 else -1))
                x = icon_center_x + int(radius * (1 if angle_rad >= 0 else -1))
                x = icon_center_x + int(radius * (1 if (i * 72 - 90) >= 0 else -1))
                x = icon_center_x + int(radius * (angle_rad >= 0 if 1 else -1))
                x = icon_center_x + int(radius * (1 if angle_rad >= 0 else -1))
                # 简单的五角星
                if i == 0:
                    draw.polygon([
                        (icon_center_x, icon_center_y - 25),
                        (icon_center_x + 8, icon_center_y - 8),
                        (icon_center_x + 25, icon_center_y - 8),
                        (icon_center_x + 12, icon_center_y + 2),
                        (icon_center_x + 16, icon_center_y + 20),
                        (icon_center_x, icon_center_y + 10),
                        (icon_center_x - 16, icon_center_y + 20),
                        (icon_center_x - 12, icon_center_y + 2),
                        (icon_center_x - 25, icon_center_y - 8),
                        (icon_center_x - 8, icon_center_y - 8),
                    ], fill=(80, 150, 200), outline=(40, 100, 150))
        elif card_type == 'trap':
            # 陷阱卡图标 - 骷髅头
            draw.ellipse([icon_center_x - 15, icon_center_y - 20, 
                         icon_center_x + 15, icon_center_y + 5], 
                        fill=(200, 200, 200), outline=(100, 100, 100))
            # 眼睛
            draw.ellipse([icon_center_x - 10, icon_center_y - 10, 
                         icon_center_x - 5, icon_center_y - 5], 
                        fill=(50, 50, 50), outline=None)
            draw.ellipse([icon_center_x + 5, icon_center_y - 10, 
                         icon_center_x + 10, icon_center_y - 5], 
                        fill=(50, 50, 50), outline=None)
            # 鼻子
            draw.polygon([(icon_center_x, icon_center_y), 
                         (icon_center_x - 3, icon_center_y + 5),
                         (icon_center_x + 3, icon_center_y + 5)], 
                        fill=(150, 150, 150), outline=None)
        
        # 绘制描述区域
        desc_area_top = icon_area_top + icon_area_height + 5
        draw.rectangle([CARD_BORDER + 10, desc_area_top, 
                        CARD_WIDTH - CARD_BORDER - 10, CARD_HEIGHT - CARD_BORDER - 10], 
                       outline=border_color, width=1)
        
        return card
    
    # 生成三种类型的卡牌模板
    for card_type in ['monster', 'spell', 'trap']:
        card = draw_card_base(card_type)
        card.save(os.path.join('assets', f'{card_type}_card.png'))
        print(f"  卡牌模板已保存: assets/{card_type}_card.png")
    
    # 生成卡牌背面
    card_back = Image.new('RGB', (CARD_WIDTH, CARD_HEIGHT), (50, 50, 100))
    draw = ImageDraw.Draw(card_back)
    draw.rectangle([0, 0, CARD_WIDTH-1, CARD_HEIGHT-1], outline=(100, 100, 150), width=CARD_BORDER)
    
    # 背面图案
    for i in range(4):
        for j in range(6):
            x = CARD_BORDER + 10 + i * 25
            y = CARD_BORDER + 10 + j * 25
            draw.rectangle([x, y, x + 20, y + 20], 
                          fill=(70, 70, 120) if (i + j) % 2 == 0 else (60, 60, 110),
                          outline=None)
    
    card_back.save(os.path.join('assets', 'card_back.png'))
    print("  卡牌背面已保存: assets/card_back.png")


def create_character_images():
    """
    创建角色图片
    """
    print("生成角色图片...")
    
    # 玩家角色
    player_size = 150
    player = Image.new('RGBA', (player_size, player_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(player)
    
    # 绘制玩家角色（简单的骑士形象）
    # 身体
    draw.ellipse([40, 60, 110, 130], fill=(100, 150, 200), outline=(50, 100, 150), width=2)
    
    # 头部
    draw.ellipse([50, 20, 100, 70], fill=(220, 180, 140), outline=(180, 140, 100), width=2)
    
    # 头盔
    draw.polygon([(50, 30), (75, 10), (100, 30)], fill=(180, 180, 200), outline=(150, 150, 170), width=2)
    
    # 眼睛
    draw.ellipse([60, 40, 65, 45], fill=(50, 50, 50), outline=None)
    draw.ellipse([85, 40, 90, 45], fill=(50, 50, 50), outline=None)
    
    # 剑
    draw.rectangle([115, 50, 125, 130], fill=(180, 180, 200), outline=(150, 150, 170), width=1)
    draw.rectangle([110, 70, 130, 80], fill=(100, 80, 60), outline=(80, 60, 40), width=1)
    
    player.save(os.path.join('assets', 'player.png'))
    print("  玩家角色已保存: assets/player.png")
    
    # 敌人角色
    enemy = Image.new('RGBA', (player_size, player_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(enemy)
    
    # 绘制敌人角色（简单的怪物形象）
    # 身体
    draw.ellipse([35, 65, 115, 140], fill=(150, 50, 50), outline=(100, 30, 30), width=2)
    
    # 头部
    draw.ellipse([45, 25, 105, 75], fill=(180, 60, 60), outline=(130, 40, 40), width=2)
    
    # 角
    draw.polygon([(50, 30), (40, 5), (60, 25)], fill=(100, 50, 50), outline=(80, 30, 30), width=1)
    draw.polygon([(100, 30), (110, 5), (90, 25)], fill=(100, 50, 50), outline=(80, 30, 30), width=1)
    
    # 眼睛（红色发光）
    draw.ellipse([55, 40, 65, 50], fill=(255, 200, 0), outline=None)
    draw.ellipse([85, 40, 95, 50], fill=(255, 200, 0), outline=None)
    
    # 爪子
    draw.polygon([(30, 100), (20, 95), (25, 105)], fill=(100, 50, 50), outline=(80, 30, 30), width=1)
    draw.polygon([(120, 100), (130, 95), (125, 105)], fill=(100, 50, 50), outline=(80, 30, 30), width=1)
    
    enemy.save(os.path.join('assets', 'enemy.png'))
    print("  敌人角色已保存: assets/enemy.png")


def create_button_images():
    """
    创建按钮图片
    """
    print("生成按钮图片...")
    
    button_width = BUTTON_WIDTH
    button_height = BUTTON_HEIGHT
    
    # 普通按钮
    normal_button = Image.new('RGBA', (button_width, button_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(normal_button)
    
    # 圆角矩形
    radius = BUTTON_RADIUS
    draw.rounded_rectangle([0, 0, button_width, button_height], 
                           radius=radius, 
                           fill=(80, 120, 180), 
                           outline=(50, 80, 140), 
                           width=3)
    
    # 高光效果
    draw.rounded_rectangle([3, 3, button_width-3, button_height//2], 
                           radius=radius-3, 
                           fill=(100, 150, 200, 100), 
                           outline=None)
    
    normal_button.save(os.path.join('assets', 'button_normal.png'))
    print("  普通按钮已保存: assets/button_normal.png")
    
    # 悬停按钮
    hover_button = Image.new('RGBA', (button_width, button_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(hover_button)
    
    draw.rounded_rectangle([0, 0, button_width, button_height], 
                           radius=radius, 
                           fill=(100, 150, 200), 
                           outline=(70, 100, 160), 
                           width=3)
    
    draw.rounded_rectangle([3, 3, button_width-3, button_height//2], 
                           radius=radius-3, 
                           fill=(120, 180, 220, 100), 
                           outline=None)
    
    hover_button.save(os.path.join('assets', 'button_hover.png'))
    print("  悬停按钮已保存: assets/button_hover.png")
    
    # 点击按钮
    pressed_button = Image.new('RGBA', (button_width, button_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(pressed_button)
    
    draw.rounded_rectangle([0, 0, button_width, button_height], 
                           radius=radius, 
                           fill=(60, 100, 160), 
                           outline=(40, 70, 120), 
                           width=3)
    
    pressed_button.save(os.path.join('assets', 'button_pressed.png'))
    print("  点击按钮已保存: assets/button_pressed.png")


def create_health_bar_images():
    """
    创建血条图片
    """
    print("生成血条图片...")
    
    bar_width = 200
    bar_height = 30
    
    # 血条背景
    bar_bg = Image.new('RGBA', (bar_width, bar_height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(bar_bg)
    
    draw.rounded_rectangle([0, 0, bar_width, bar_height], 
                           radius=5, 
                           fill=(50, 50, 50), 
                           outline=(100, 100, 100), 
                           width=2)
    
    bar_bg.save(os.path.join('assets', 'health_bar_bg.png'))
    print("  血条背景已保存: assets/health_bar_bg.png")
    
    # 生命值填充（红色）
    health_fill = Image.new('RGBA', (bar_width - 4, bar_height - 4), (0, 0, 0, 0))
    draw = ImageDraw.Draw(health_fill)
    
    draw.rounded_rectangle([0, 0, bar_width - 4, bar_height - 4], 
                           radius=3, 
                           fill=(200, 50, 50), 
                           outline=None)
    
    health_fill.save(os.path.join('assets', 'health_fill.png'))
    print("  生命值填充已保存: assets/health_fill.png")
    
    # 能量条填充（蓝色）
    energy_fill = Image.new('RGBA', (bar_width - 4, bar_height - 4), (0, 0, 0, 0))
    draw = ImageDraw.Draw(energy_fill)
    
    draw.rounded_rectangle([0, 0, bar_width - 4, bar_height - 4], 
                           radius=3, 
                           fill=(50, 100, 200), 
                           outline=None)
    
    energy_fill.save(os.path.join('assets', 'energy_fill.png'))
    print("  能量条填充已保存: assets/energy_fill.png")


def create_victory_defeat_images():
    """
    创建胜利和失败图片
    """
    print("生成胜利/失败图片...")
    
    size = 400
    
    # 胜利图片
    victory = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(victory)
    
    # 金色背景
    draw.ellipse([50, 50, 350, 350], fill=(255, 215, 0, 200), outline=(200, 170, 0), width=5)
    
    # 星星
    for i in range(5):
        angle = i * 72 - 90
        x = int(200 + 100 * (angle >= 0 if 1 else -1))
        y = int(200 + 100 * (angle >= 0 if 1 else -1))
        # 简单的五角星位置
        if i == 0:
            draw.ellipse([180, 100, 220, 140], fill=(255, 255, 255), outline=(200, 200, 200), width=2)
        elif i == 1:
            draw.ellipse([280, 150, 320, 190], fill=(255, 255, 255), outline=(200, 200, 200), width=2)
        elif i == 2:
            draw.ellipse([250, 260, 290, 300], fill=(255, 255, 255), outline=(200, 200, 200), width=2)
        elif i == 3:
            draw.ellipse([140, 260, 180, 300], fill=(255, 255, 255), outline=(200, 200, 200), width=2)
        elif i == 4:
            draw.ellipse([110, 150, 150, 190], fill=(255, 255, 255), outline=(200, 200, 200), width=2)
    
    victory.save(os.path.join('assets', 'victory.png'))
    print("  胜利图片已保存: assets/victory.png")
    
    # 失败图片
    defeat = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(defeat)
    
    # 深色背景
    draw.ellipse([50, 50, 350, 350], fill=(80, 50, 50, 200), outline=(50, 30, 30), width=5)
    
    # X形状
    draw.line([120, 120, 280, 280], fill=(200, 50, 50), width=20)
    draw.line([280, 120, 120, 280], fill=(200, 50, 50), width=20)
    
    defeat.save(os.path.join('assets', 'defeat.png'))
    print("  失败图片已保存: assets/defeat.png")


def main():
    """
    主函数
    """
    print("=" * 50)
    print("开始生成游戏素材...")
    print("=" * 50)
    
    # 确保assets目录存在
    if not os.path.exists('assets'):
        os.makedirs('assets')
        print("创建assets目录")
    
    # 生成各种素材
    create_background()
    create_card_templates()
    create_character_images()
    create_button_images()
    create_health_bar_images()
    create_victory_defeat_images()
    
    print("=" * 50)
    print("素材生成完成!")
    print("=" * 50)


if __name__ == "__main__":
    main()
