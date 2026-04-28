# -*- coding: utf-8 -*-
"""
游戏管理器
负责管理游戏状态、战斗逻辑、回合制等
"""

import pygame
import os
from .game_state import GameState, TurnPhase, BattleResult
from characters.player import Player
from characters.enemy import Enemy
from cards.card import MonsterCard, TrapCard
from cards.card_types import check_attribute_advantage
from ui.menu import MainMenu, GameOverMenu, HelpMenu
from ui.button import Button
from ui.card_renderer import CardRenderer
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    STATE_MENU, STATE_PLAYING, STATE_PLAYER_TURN, STATE_ENEMY_TURN,
    STATE_GAME_OVER, STATE_VICTORY, STATE_DEFEAT,
    MAX_HAND_SIZE, CARD_WIDTH, CARD_HEIGHT,
    FONT_SIZE_MEDIUM, FONT_SIZE_SMALL,
    WHITE, BLACK, GRAY, RED, GREEN, BLUE, YELLOW
)


class GameManager:
    """
    游戏管理器类
    """
    
    def __init__(self, screen):
        """
        初始化游戏管理器
        
        参数:
            screen: 游戏屏幕
        """
        self.screen = screen
        self.state = GameState.MENU
        
        # 游戏对象
        self.player = None
        self.enemy = None
        
        # UI组件
        self.main_menu = None
        self.game_over_menu = None
        self.help_menu = None
        self.card_renderer = CardRenderer()
        self.buttons = []
        
        # 游戏状态
        self.turn_phase = TurnPhase.MAIN
        self.current_turn = 0
        self.selected_card = None
        self.selected_monster = None
        self.is_victory = False
        
        # 消息系统
        self.message = ""
        self.message_timer = 0
        
        # 背景
        self.background = None
        
        # 字体
        self.fonts = {}
        self._init_fonts()
        
        # 初始化
        self._init_ui()
        self._load_background()
    
    def _init_fonts(self):
        """
        初始化字体
        """
        font_sizes = {
            'medium': FONT_SIZE_MEDIUM,
            'small': FONT_SIZE_SMALL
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
    
    def _init_ui(self):
        """
        初始化UI组件
        """
        # 主菜单
        self.main_menu = MainMenu(self.screen, self)
        
        # 游戏中的按钮
        center_x = SCREEN_WIDTH // 2
        
        # 结束回合按钮
        self.end_turn_button = Button(
            x=center_x + 400,
            y=SCREEN_HEIGHT - 100,
            text="结束回合",
            width=120,
            height=40,
            callback=self._end_player_turn
        )
        self.buttons.append(self.end_turn_button)
        
        # 攻击按钮
        self.attack_button = Button(
            x=center_x + 400,
            y=SCREEN_HEIGHT - 150,
            text="攻击",
            width=120,
            height=40,
            callback=self._execute_attack
        )
        self.attack_button.disable()
        self.buttons.append(self.attack_button)
        
        # 打出卡牌按钮
        self.play_card_button = Button(
            x=center_x + 400,
            y=SCREEN_HEIGHT - 200,
            text="打出卡牌",
            width=120,
            height=40,
            callback=self._play_selected_card
        )
        self.play_card_button.disable()
        self.buttons.append(self.play_card_button)
    
    def _load_background(self):
        """
        加载背景图片
        """
        try:
            background_path = os.path.join('assets', 'background.png')
            if os.path.exists(background_path):
                self.background = pygame.image.load(background_path).convert()
                self.background = pygame.transform.scale(self.background, 
                                                          (SCREEN_WIDTH, SCREEN_HEIGHT))
        except:
            self.background = None
    
    def start_new_game(self):
        """
        开始新游戏
        """
        # 创建玩家和敌人
        self.player = Player(name="玩家")
        self.enemy = Enemy(name="敌人", difficulty=2)
        
        # 初始抽牌
        self.player.draw_cards(5)
        self.enemy.draw_cards(5)
        
        # 重置游戏状态
        self.state = GameState.PLAYER_TURN
        self.turn_phase = TurnPhase.MAIN
        self.current_turn = 1
        self.selected_card = None
        self.selected_monster = None
        
        # 显示消息
        self.show_message("游戏开始！你的回合")
        
        # 启用按钮
        self.end_turn_button.enable()
    
    def go_to_menu(self):
        """
        返回主菜单
        """
        self.state = GameState.MENU
        self.game_over_menu = None
        self.help_menu = None
    
    def show_help(self):
        """
        显示帮助界面
        """
        self.state = GameState.HELP
        self.help_menu = HelpMenu(self.screen, self)
    
    def show_message(self, message, duration=2):
        """
        显示消息
        
        参数:
            message: 消息文本
            duration: 持续时间（秒）
        """
        self.message = message
        self.message_timer = duration * FPS
    
    def update(self):
        """
        更新游戏状态
        """
        # 更新消息计时器
        if self.message_timer > 0:
            self.message_timer -= 1
            if self.message_timer <= 0:
                self.message = ""
        
        # 根据游戏状态进行更新
        if self.state == GameState.MENU:
            self._update_menu()
        elif self.state == GameState.HELP:
            self._update_help()
        elif self.state == GameState.PLAYER_TURN:
            self._update_player_turn()
        elif self.state == GameState.ENEMY_TURN:
            self._update_enemy_turn()
        elif self.state in [GameState.VICTORY, GameState.DEFEAT, GameState.GAME_OVER]:
            self._update_game_over()
        
        # 检查游戏结束
        self._check_game_over()
    
    def _update_menu(self):
        """
        更新主菜单
        """
        mouse_pos = pygame.mouse.get_pos()
        self.main_menu.update(mouse_pos)
    
    def _update_help(self):
        """
        更新帮助界面
        """
        if self.help_menu:
            mouse_pos = pygame.mouse.get_pos()
            self.help_menu.update(mouse_pos)
    
    def _update_player_turn(self):
        """
        更新玩家回合
        """
        mouse_pos = pygame.mouse.get_pos()
        
        # 更新按钮状态
        for button in self.buttons:
            button.update(mouse_pos)
        
        # 更新按钮启用状态
        self._update_button_states()
    
    def _update_enemy_turn(self):
        """
        更新敌人回合
        """
        # 简单的延迟模拟AI思考
        if not hasattr(self, 'enemy_turn_started'):
            self.enemy_turn_started = True
            self.enemy_turn_step = 0
            self.enemy_action_delay = 30  # 0.5秒
        
        if self.enemy_action_delay > 0:
            self.enemy_action_delay -= 1
            return
        
        # 执行敌人回合
        if self.enemy_turn_step == 0:
            # 开始敌人回合
            self.enemy.take_turn(self)
            self.show_message("敌人回合")
            self.enemy_turn_step = 1
            self.enemy_action_delay = 60
        elif self.enemy_turn_step == 1:
            # 敌人回合结束
            self.enemy.end_turn(self)
            self.enemy_turn_step = 2
            self.enemy_action_delay = 30
        elif self.enemy_turn_step == 2:
            # 切换到玩家回合
            self._start_player_turn()
    
    def _update_game_over(self):
        """
        更新游戏结束状态
        """
        if self.game_over_menu:
            mouse_pos = pygame.mouse.get_pos()
            self.game_over_menu.update(mouse_pos)
    
    def _update_button_states(self):
        """
        更新按钮启用状态
        """
        # 打出卡牌按钮
        if self.selected_card and self.player.can_play_card(self.selected_card):
            self.play_card_button.enable()
        else:
            self.play_card_button.disable()
        
        # 攻击按钮
        if self.selected_monster and self.selected_monster.can_attack and not self.selected_monster.attacked_this_turn:
            self.attack_button.enable()
        else:
            self.attack_button.disable()
    
    def _start_player_turn(self):
        """
        开始玩家回合
        """
        self.state = GameState.PLAYER_TURN
        self.current_turn += 1
        self.player.take_turn(self)
        self.selected_card = None
        self.selected_monster = None
        
        # 重置敌人回合状态
        if hasattr(self, 'enemy_turn_started'):
            delattr(self, 'enemy_turn_started')
        
        self.show_message(f"第 {self.current_turn} 回合 - 你的回合")
    
    def _end_player_turn(self):
        """
        结束玩家回合
        """
        self.player.end_turn(self)
        self.state = GameState.ENEMY_TURN
        self.selected_card = None
        self.selected_monster = None
        self.show_message("敌人回合开始...")
    
    def _play_selected_card(self):
        """
        打出选中的卡牌
        """
        if self.selected_card:
            success = self.selected_card.play(self)
            if success:
                self.show_message(f"打出了 {self.selected_card.name}")
                self.selected_card = None
            else:
                self.show_message("无法打出此卡牌")
    
    def _execute_attack(self):
        """
        执行攻击
        """
        if self.selected_monster:
            # 如果敌方场上有怪兽，选择攻击力最低的作为目标
            target = None
            if self.enemy.field:
                # 选择攻击力最低的怪兽
                self.enemy.field.sort(key=lambda m: m.attack)
                target = self.enemy.field[0]
            
            # 执行攻击
            success = self.execute_attack(self.selected_monster, target)
            if success:
                self.selected_monster.attacked_this_turn = True
                self.selected_monster = None
            else:
                self.show_message("攻击失败")
    
    def execute_attack(self, attacker, target):
        """
        执行攻击
        
        参数:
            attacker: 攻击怪兽
            target: 目标 (None表示直接攻击玩家)
            
        返回:
            是否成功
        """
        # 检查攻击条件
        if not isinstance(attacker, MonsterCard):
            return False
        
        if not attacker.can_attack or attacker.attacked_this_turn:
            return False
        
        # 触发陷阱
        self._trigger_traps('on_attack', attacker)
        
        # 执行攻击
        if target is None:
            # 直接攻击角色
            if attacker in self.player.field:
                # 玩家攻击敌人
                damage = attacker.attack
                actual_damage = self.enemy.take_damage(damage)
                self.show_message(f"{attacker.name} 对敌人造成 {actual_damage} 点伤害！")
                self._trigger_traps('on_damage', attacker, self.enemy)
            else:
                # 敌人攻击玩家
                damage = attacker.attack
                actual_damage = self.player.take_damage(damage)
                self.show_message(f"{attacker.name} 对你造成 {actual_damage} 点伤害！")
                self._trigger_traps('on_damage', attacker, self.player)
        else:
            # 攻击怪兽
            if not isinstance(target, MonsterCard):
                return False
            
            # 计算战斗结果
            battle_result = self._calculate_battle(attacker, target)
            
            # 应用战斗结果
            self._apply_battle_result(battle_result, attacker, target)
            
            # 显示消息
            msg = f"{attacker.name} 攻击了 {target.name}"
            if battle_result.attribute_advantage != 0:
                if battle_result.attribute_advantage > 0:
                    msg += " (属性克制！)"
                else:
                    msg += " (被克制)"
            self.show_message(msg)
        
        return True
    
    def _calculate_battle(self, attacker, defender):
        """
        计算战斗结果
        
        参数:
            attacker: 攻击怪兽
            defender: 防守怪兽
            
        返回:
            BattleResult对象
        """
        result = BattleResult()
        
        # 检查属性克制
        result.attribute_advantage = check_attribute_advantage(attacker.attribute, defender.attribute)
        
        # 计算伤害
        # 攻击方克制：攻击力*1.5
        # 防守方克制：攻击力*0.75
        atk_modifier = 1.0
        if result.attribute_advantage > 0:
            atk_modifier = 1.5
        elif result.attribute_advantage < 0:
            atk_modifier = 0.75
        
        attacker_atk = int(attacker.attack * atk_modifier)
        
        # 计算伤害
        result.damage_to_defender = max(0, attacker_atk - defender.defense)
        result.damage_to_attacker = max(0, defender.attack - attacker.defense)
        
        # 判断是否被消灭
        result.attacker_destroyed = result.damage_to_attacker > 0
        result.defender_destroyed = result.damage_to_defender > 0
        
        return result
    
    def _apply_battle_result(self, battle_result, attacker, defender):
        """
        应用战斗结果
        
        参数:
            battle_result: 战斗结果
            attacker: 攻击怪兽
            defender: 防守怪兽
        """
        # 找出攻击方和防守方的所有者
        attacker_owner = None
        defender_owner = None
        
        if attacker in self.player.field:
            attacker_owner = self.player
        elif attacker in self.enemy.field:
            attacker_owner = self.enemy
        
        if defender in self.player.field:
            defender_owner = self.player
        elif defender in self.enemy.field:
            defender_owner = self.enemy
        
        # 应用伤害（如果攻击方被消灭，也会受到伤害）
        if battle_result.attacker_destroyed and attacker_owner:
            # 从场上移除并添加到弃牌堆
            if attacker in attacker_owner.field:
                attacker_owner.field.remove(attacker)
            attacker_owner.discard_pile.append(attacker)
            self.show_message(f"{attacker.name} 被消灭了！")
        
        if battle_result.defender_destroyed and defender_owner:
            # 从场上移除并添加到弃牌堆
            if defender in defender_owner.field:
                defender_owner.field.remove(defender)
            defender_owner.discard_pile.append(defender)
            self.show_message(f"{defender.name} 被消灭了！")
        
        # 对角色造成溢出伤害
        if battle_result.defender_destroyed and defender_owner:
            overflow_damage = battle_result.damage_to_defender
            if overflow_damage > 0:
                defender_owner.take_damage(overflow_damage)
                self.show_message(f"溢出伤害 {overflow_damage} 点！")
    
    def _trigger_traps(self, condition, *args):
        """
        触发陷阱
        
        参数:
            condition: 触发条件
            *args: 额外参数
        """
        # 检查玩家陷阱
        for trap in self.player.traps[:]:
            if trap.can_trigger(condition):
                trap.trigger(self)
                self.show_message(f"触发陷阱：{trap.name}")
        
        # 检查敌人陷阱
        for trap in self.enemy.traps[:]:
            if trap.can_trigger(condition):
                trap.trigger(self)
                self.show_message(f"敌人触发陷阱：{trap.name}")
    
    def _check_game_over(self):
        """
        检查游戏是否结束
        """
        if self.state in [GameState.MENU, GameState.GAME_OVER, 
                          GameState.VICTORY, GameState.DEFEAT]:
            return
        
        if not self.player or not self.enemy:
            return
        
        # 检查玩家是否死亡
        if not self.player.is_alive:
            self.state = GameState.DEFEAT
            self.is_victory = False
            self.game_over_menu = GameOverMenu(self.screen, self, False)
            self.show_message("你输了！")
        
        # 检查敌人是否死亡
        elif not self.enemy.is_alive:
            self.state = GameState.VICTORY
            self.is_victory = True
            self.game_over_menu = GameOverMenu(self.screen, self, True)
            self.show_message("你赢了！")
    
    def draw_cards(self, count, player=None):
        """
        抽牌
        
        参数:
            count: 抽牌数量
            player: 抽牌的玩家 (默认是当前玩家)
        """
        if player is None:
            player = self.player
        
        drawn = player.draw_cards(count)
        if drawn > 0:
            self.show_message(f"抽取了 {drawn} 张卡牌")
    
    def handle_click(self, pos):
        """
        处理点击事件
        
        参数:
            pos: 点击位置
        """
        if self.state == GameState.MENU:
            self.main_menu.handle_click(pos)
        elif self.state == GameState.HELP:
            if self.help_menu:
                self.help_menu.handle_click(pos)
        elif self.state == GameState.PLAYER_TURN:
            self._handle_player_click(pos)
        elif self.state in [GameState.VICTORY, GameState.DEFEAT, GameState.GAME_OVER]:
            if self.game_over_menu:
                self.game_over_menu.handle_click(pos)
    
    def _handle_player_click(self, pos):
        """
        处理玩家回合的点击事件
        """
        # 先检查按钮
        for button in self.buttons:
            if button.handle_click(pos):
                return
        
        # 检查手牌
        self._check_hand_click(pos)
        
        # 检查场上怪兽
        self._check_field_click(pos)
    
    def _check_hand_click(self, pos):
        """
        检查手牌点击
        """
        # 计算手牌区域
        hand_start_x = (SCREEN_WIDTH - len(self.player.hand) * (CARD_WIDTH + 10)) // 2
        hand_y = SCREEN_HEIGHT - CARD_HEIGHT - 50
        
        for i, card in enumerate(self.player.hand):
            card_x = hand_start_x + i * (CARD_WIDTH + 10)
            card_rect = pygame.Rect(card_x, hand_y, CARD_WIDTH, CARD_HEIGHT)
            
            if card_rect.collidepoint(pos):
                # 取消之前的选择
                if self.selected_card:
                    self.selected_card.selected = False
                
                # 选择新卡牌
                self.selected_card = card
                card.selected = True
                self.show_message(f"选中: {card.name}")
                return
        
        # 点击了其他地方，取消选择
        if self.selected_card:
            self.selected_card.selected = False
            self.selected_card = None
    
    def _check_field_click(self, pos):
        """
        检查场上怪兽点击
        """
        # 玩家场上
        player_field_start_x = (SCREEN_WIDTH - len(self.player.field) * (CARD_WIDTH * 0.6 + 10)) // 2
        player_field_y = SCREEN_HEIGHT - CARD_HEIGHT - 280
        
        for i, monster in enumerate(self.player.field):
            monster_x = player_field_start_x + i * (CARD_WIDTH * 0.6 + 10)
            monster_rect = pygame.Rect(monster_x, player_field_y, 
                                       int(CARD_WIDTH * 0.6), int(CARD_HEIGHT * 0.6))
            
            if monster_rect.collidepoint(pos):
                # 取消之前的选择
                if self.selected_monster:
                    self.selected_monster.selected = False
                
                # 选择新怪兽
                self.selected_monster = monster
                monster.selected = True
                
                if monster.can_attack and not monster.attacked_this_turn:
                    self.show_message(f"选中: {monster.name} (可攻击)")
                else:
                    self.show_message(f"选中: {monster.name} (不可攻击)")
                return
        
        # 敌人场上
        enemy_field_start_x = (SCREEN_WIDTH - len(self.enemy.field) * (CARD_WIDTH * 0.6 + 10)) // 2
        enemy_field_y = 150
        
        for i, monster in enumerate(self.enemy.field):
            monster_x = enemy_field_start_x + i * (CARD_WIDTH * 0.6 + 10)
            monster_rect = pygame.Rect(monster_x, enemy_field_y, 
                                       int(CARD_WIDTH * 0.6), int(CARD_HEIGHT * 0.6))
            
            if monster_rect.collidepoint(pos):
                # 如果选中了可以攻击的怪兽，攻击这个目标
                if self.selected_monster and self.selected_monster.can_attack and not self.selected_monster.attacked_this_turn:
                    self.execute_attack(self.selected_monster, monster)
                    self.selected_monster.attacked_this_turn = True
                    self.selected_monster.selected = False
                    self.selected_monster = None
                return
    
    def handle_key_press(self, key):
        """
        处理按键事件
        
        参数:
            key: 按键代码
        """
        # ESC键取消选择
        if key == pygame.K_ESCAPE:
            if self.selected_card:
                self.selected_card.selected = False
                self.selected_card = None
            if self.selected_monster:
                self.selected_monster.selected = False
                self.selected_monster = None
    
    def draw(self):
        """
        绘制游戏
        """
        if self.state == GameState.MENU:
            self._draw_menu()
        elif self.state == GameState.HELP:
            self._draw_help()
        elif self.state in [GameState.PLAYER_TURN, GameState.ENEMY_TURN]:
            self._draw_gameplay()
        elif self.state in [GameState.VICTORY, GameState.DEFEAT, GameState.GAME_OVER]:
            self._draw_gameplay()
            if self.game_over_menu:
                self.game_over_menu.draw()
    
    def _draw_menu(self):
        """
        绘制主菜单
        """
        self.main_menu.draw()
    
    def _draw_help(self):
        """
        绘制帮助界面
        """
        if self.help_menu:
            self.help_menu.draw()
    
    def _draw_gameplay(self):
        """
        绘制游戏画面
        """
        # 绘制背景
        if self.background:
            self.screen.blit(self.background, (0, 0))
        else:
            self.screen.fill((20, 30, 50))
        
        # 绘制敌人区域
        self._draw_enemy_area()
        
        # 绘制玩家区域
        self._draw_player_area()
        
        # 绘制按钮
        for button in self.buttons:
            button.draw(self.screen)
        
        # 绘制消息
        self._draw_message()
        
        # 绘制回合信息
        self._draw_turn_info()
    
    def _draw_enemy_area(self):
        """
        绘制敌人区域
        """
        if not self.enemy:
            return
        
        # 敌人信息区域
        info_x = 50
        info_y = 50
        
        # 敌人名称
        name_surface = self.fonts['medium'].render(self.enemy.name, True, RED)
        self.screen.blit(name_surface, (info_x, info_y))
        
        # 生命值条
        hp_bar_width = 200
        hp_bar_height = 20
        hp_x = info_x
        hp_y = info_y + 30
        
        # 背景
        pygame.draw.rect(self.screen, (50, 50, 50), 
                        (hp_x, hp_y, hp_bar_width, hp_bar_height))
        
        # 填充
        hp_percent = self.enemy.get_hp_percentage()
        fill_width = int(hp_bar_width * hp_percent)
        pygame.draw.rect(self.screen, RED, 
                        (hp_x, hp_y, fill_width, hp_bar_height))
        
        # 边框
        pygame.draw.rect(self.screen, WHITE, 
                        (hp_x, hp_y, hp_bar_width, hp_bar_height), 2)
        
        # 生命值文本
        hp_text = f"HP: {self.enemy.hp}/{self.enemy.max_hp}"
        hp_surface = self.fonts['small'].render(hp_text, True, WHITE)
        self.screen.blit(hp_surface, (hp_x, hp_y + hp_bar_height + 5))
        
        # 能量条
        energy_bar_width = 150
        energy_bar_height = 15
        energy_x = info_x
        energy_y = hp_y + hp_bar_height + 30
        
        pygame.draw.rect(self.screen, (50, 50, 50), 
                        (energy_x, energy_y, energy_bar_width, energy_bar_height))
        
        energy_percent = self.enemy.get_energy_percentage()
        fill_width = int(energy_bar_width * energy_percent)
        pygame.draw.rect(self.screen, BLUE, 
                        (energy_x, energy_y, fill_width, energy_bar_height))
        
        pygame.draw.rect(self.screen, WHITE, 
                        (energy_x, energy_y, energy_bar_width, energy_bar_height), 2)
        
        energy_text = f"能量: {self.enemy.energy}/{self.enemy.max_energy}"
        energy_surface = self.fonts['small'].render(energy_text, True, WHITE)
        self.screen.blit(energy_surface, (energy_x, energy_y + energy_bar_height + 5))
        
        # 敌人场上怪兽
        field_start_x = (SCREEN_WIDTH - len(self.enemy.field) * (CARD_WIDTH * 0.6 + 10)) // 2
        field_y = 150
        
        for i, monster in enumerate(self.enemy.field):
            monster_x = field_start_x + i * (CARD_WIDTH * 0.6 + 10)
            self.card_renderer.render_mini_card(self.screen, monster, monster_x, field_y, 0.6)
        
        # 敌人手牌（背面）
        hand_start_x = (SCREEN_WIDTH - len(self.enemy.hand) * (CARD_WIDTH * 0.4 + 5)) // 2
        hand_y = 50
        
        for i in range(len(self.enemy.hand)):
            card_x = hand_start_x + i * (CARD_WIDTH * 0.4 + 5)
            self.card_renderer.render_card_back(self.screen, card_x, hand_y, 0.4)
    
    def _draw_player_area(self):
        """
        绘制玩家区域
        """
        if not self.player:
            return
        
        # 玩家信息区域
        info_x = 50
        info_y = SCREEN_HEIGHT - 120
        
        # 玩家名称
        name_surface = self.fonts['medium'].render(self.player.name, True, GREEN)
        self.screen.blit(name_surface, (info_x, info_y))
        
        # 生命值条
        hp_bar_width = 200
        hp_bar_height = 20
        hp_x = info_x
        hp_y = info_y + 30
        
        pygame.draw.rect(self.screen, (50, 50, 50), 
                        (hp_x, hp_y, hp_bar_width, hp_bar_height))
        
        hp_percent = self.player.get_hp_percentage()
        fill_width = int(hp_bar_width * hp_percent)
        pygame.draw.rect(self.screen, GREEN, 
                        (hp_x, hp_y, fill_width, hp_bar_height))
        
        pygame.draw.rect(self.screen, WHITE, 
                        (hp_x, hp_y, hp_bar_width, hp_bar_height), 2)
        
        hp_text = f"HP: {self.player.hp}/{self.player.max_hp}"
        hp_surface = self.fonts['small'].render(hp_text, True, WHITE)
        self.screen.blit(hp_surface, (hp_x, hp_y + hp_bar_height + 5))
        
        # 能量条
        energy_bar_width = 150
        energy_bar_height = 15
        energy_x = info_x
        energy_y = hp_y + hp_bar_height + 30
        
        pygame.draw.rect(self.screen, (50, 50, 50), 
                        (energy_x, energy_y, energy_bar_width, energy_bar_height))
        
        energy_percent = self.player.get_energy_percentage()
        fill_width = int(energy_bar_width * energy_percent)
        pygame.draw.rect(self.screen, BLUE, 
                        (energy_x, energy_y, fill_width, energy_bar_height))
        
        pygame.draw.rect(self.screen, WHITE, 
                        (energy_x, energy_y, energy_bar_width, energy_bar_height), 2)
        
        energy_text = f"能量: {self.player.energy}/{self.player.max_energy}"
        energy_surface = self.fonts['small'].render(energy_text, True, WHITE)
        self.screen.blit(energy_surface, (energy_x, energy_y + energy_bar_height + 5))
        
        # 玩家场上怪兽
        field_start_x = (SCREEN_WIDTH - len(self.player.field) * (CARD_WIDTH * 0.6 + 10)) // 2
        field_y = SCREEN_HEIGHT - CARD_HEIGHT - 280
        
        for i, monster in enumerate(self.player.field):
            monster_x = field_start_x + i * (CARD_WIDTH * 0.6 + 10)
            self.card_renderer.render_mini_card(self.screen, monster, monster_x, field_y, 0.6)
        
        # 玩家手牌
        hand_start_x = (SCREEN_WIDTH - len(self.player.hand) * (CARD_WIDTH + 10)) // 2
        hand_y = SCREEN_HEIGHT - CARD_HEIGHT - 50
        
        for i, card in enumerate(self.player.hand):
            card_x = hand_start_x + i * (CARD_WIDTH + 10)
            self.card_renderer.render_card(self.screen, card, card_x, hand_y, 
                                           selected=card.selected)
    
    def _draw_message(self):
        """
        绘制消息
        """
        if self.message and self.message_timer > 0:
            # 半透明背景
            msg_surface = self.fonts['medium'].render(self.message, True, YELLOW)
            msg_rect = msg_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=SCREEN_HEIGHT // 2)
            
            # 背景矩形
            bg_rect = pygame.Rect(msg_rect.x - 20, msg_rect.y - 10, 
                                   msg_rect.width + 40, msg_rect.height + 20)
            pygame.draw.rect(self.screen, (0, 0, 0, 180), bg_rect)
            pygame.draw.rect(self.screen, YELLOW, bg_rect, 2)
            
            self.screen.blit(msg_surface, msg_rect)
    
    def _draw_turn_info(self):
        """
        绘制回合信息
        """
        turn_text = f"回合: {self.current_turn}"
        turn_surface = self.fonts['medium'].render(turn_text, True, WHITE)
        self.screen.blit(turn_surface, (SCREEN_WIDTH // 2 - 50, 10))
        
        # 显示当前是谁的回合
        if self.state == GameState.PLAYER_TURN:
            phase_text = "你的回合"
            phase_color = GREEN
        elif self.state == GameState.ENEMY_TURN:
            phase_text = "敌人回合"
            phase_color = RED
        else:
            phase_text = ""
            phase_color = WHITE
        
        if phase_text:
            phase_surface = self.fonts['medium'].render(phase_text, True, phase_color)
            phase_rect = phase_surface.get_rect(centerx=SCREEN_WIDTH // 2, y=40)
            self.screen.blit(phase_surface, phase_rect)
