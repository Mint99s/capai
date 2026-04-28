# -*- coding: utf-8 -*-
"""
玩家类
"""

from .character import Character
from cards.deck import create_standard_deck
from config import (
    PLAYER_MAX_HP, PLAYER_MAX_ENERGY, PLAYER_STARTING_ENERGY, 
    PLAYER_ENERGY_PER_TURN
)


class Player(Character):
    """
    玩家类
    """
    
    def __init__(self, name="玩家", deck=None):
        """
        初始化玩家
        
        参数:
            name: 玩家名称
            deck: 牌组 (可选)
        """
        # 如果没有提供牌组，创建标准牌组
        if deck is None:
            deck = create_standard_deck(is_player=True)
        
        super().__init__(
            name=name,
            max_hp=PLAYER_MAX_HP,
            max_energy=PLAYER_MAX_ENERGY,
            starting_energy=PLAYER_STARTING_ENERGY,
            energy_per_turn=PLAYER_ENERGY_PER_TURN,
            deck=deck
        )
        
        # 玩家特有属性
        self.selected_card = None
        self.selected_monster = None
        self.target_monster = None
    
    def take_turn(self, game_state):
        """
        执行玩家回合
        玩家回合由用户交互控制，这里主要做初始化
        """
        # 开始回合
        self.start_turn()
        
        # 抽一张牌
        self.draw_cards(1)
        
        # 重置选择状态
        self.selected_card = None
        self.selected_monster = None
        self.target_monster = None
    
    def select_card(self, card):
        """
        选择手牌中的卡牌
        
        参数:
            card: 要选择的卡牌
        """
        # 取消之前的选择
        if self.selected_card:
            self.selected_card.selected = False
        
        # 选择新卡牌
        self.selected_card = card
        if card:
            card.selected = True
    
    def select_monster(self, monster):
        """
        选择场上的怪兽
        
        参数:
            monster: 要选择的怪兽
        """
        # 取消之前的选择
        if self.selected_monster:
            self.selected_monster.selected = False
        
        # 选择新怪兽
        self.selected_monster = monster
        if monster:
            monster.selected = True
    
    def play_selected_card(self, game_state):
        """
        播放选中的卡牌
        """
        if self.selected_card:
            # 检查是否可以播放
            if self.can_play_card(self.selected_card):
                # 播放卡牌
                success = self.selected_card.play(game_state)
                if success:
                    # 取消选择
                    self.selected_card.selected = False
                    self.selected_card = None
                return success
        return False
    
    def attack_with_selected_monster(self, game_state, target=None):
        """
        用选中的怪兽攻击
        
        参数:
            game_state: 游戏状态
            target: 攻击目标 (可以是敌方怪兽或敌方角色)
        """
        if self.selected_monster:
            # 检查是否可以攻击
            if self.selected_monster.can_attack and not self.selected_monster.attacked_this_turn:
                # 执行攻击
                success = game_state.execute_attack(self.selected_monster, target)
                if success:
                    self.selected_monster.attacked_this_turn = True
                    # 取消选择
                    self.selected_monster.selected = False
                    self.selected_monster = None
                return success
        return False
    
    def end_turn(self, game_state):
        """
        结束回合
        """
        # 触发回合结束的陷阱
        for trap in self.traps[:]:
            if trap.can_trigger('on_turn_end'):
                trap.trigger(game_state)
        
        # 取消所有选择
        if self.selected_card:
            self.selected_card.selected = False
            self.selected_card = None
        if self.selected_monster:
            self.selected_monster.selected = False
            self.selected_monster = None
    
    def get_playable_cards(self):
        """
        获取可以播放的卡牌列表
        """
        return [card for card in self.hand if self.can_play_card(card)]
    
    def get_attackable_monsters(self):
        """
        获取可以攻击的怪兽列表
        """
        return [monster for monster in self.field 
                if monster.can_attack and not monster.attacked_this_turn]
