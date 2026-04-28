# -*- coding: utf-8 -*-
"""
角色基础类
"""

from abc import ABC, abstractmethod
from typing import List
from cards.card import Card, MonsterCard, SpellCard, TrapCard
from cards.deck import Deck


class Character(ABC):
    """
    角色基础抽象类
    """
    
    def __init__(self, name, max_hp, max_energy, starting_energy, 
                 energy_per_turn, deck=None):
        """
        初始化角色
        
        参数:
            name: 角色名称
            max_hp: 最大生命值
            max_energy: 最大能量
            starting_energy: 初始能量
            energy_per_turn: 每回合恢复能量
            deck: 牌组 (可选)
        """
        self.name = name
        self.max_hp = max_hp
        self.hp = max_hp
        self.max_energy = max_energy
        self.energy = starting_energy
        self.energy_per_turn = energy_per_turn
        
        # 牌组相关
        self.deck = deck if deck else Deck()
        self.hand: List[Card] = []
        self.field: List[MonsterCard] = []
        self.traps: List[TrapCard] = []
        self.discard_pile: List[Card] = []
        
        # 状态
        self.is_alive = True
        self.defense_bonus = 0
    
    @abstractmethod
    def take_turn(self, game_state):
        """
        执行回合
        """
        pass
    
    def start_turn(self):
        """
        开始新回合
        """
        # 恢复能量
        self.energy = min(self.energy + self.energy_per_turn, self.max_energy)
        
        # 激活场上所有怪兽的攻击能力
        for monster in self.field:
            monster.activate_attack()
    
    def draw_cards(self, count=1):
        """
        抽牌
        
        参数:
            count: 抽牌数量
            
        返回:
            实际抽到的卡牌数量
        """
        drawn = 0
        for _ in range(count):
            if not self.deck.is_empty():
                cards = self.deck.draw(1)
                if cards:
                    self.hand.append(cards[0])
                    drawn += 1
            else:
                # 牌组为空，从弃牌堆洗回
                if self.discard_pile:
                    self.deck = Deck(self.discard_pile)
                    self.discard_pile = []
                    self.deck.shuffle()
                break
        return drawn
    
    def take_damage(self, damage):
        """
        受到伤害
        
        参数:
            damage: 伤害值
            
        返回:
            实际受到的伤害值
        """
        actual_damage = max(0, damage - self.defense_bonus)
        self.hp = max(0, self.hp - actual_damage)
        
        if self.hp <= 0:
            self.is_alive = False
        
        return actual_damage
    
    def heal(self, amount):
        """
        恢复生命值
        
        参数:
            amount: 恢复量
            
        返回:
            实际恢复的生命值
        """
        actual_heal = min(amount, self.max_hp - self.hp)
        self.hp = min(self.hp + amount, self.max_hp)
        return actual_heal
    
    def add_energy(self, amount):
        """
        增加能量
        
        参数:
            amount: 增加量
            
        返回:
            实际增加的能量
        """
        actual_add = min(amount, self.max_energy - self.energy)
        self.energy = min(self.energy + amount, self.max_energy)
        return actual_add
    
    def can_play_card(self, card):
        """
        检查是否可以播放卡牌
        """
        return card.can_play(self)
    
    def get_hand_size(self):
        """
        获取手牌数量
        """
        return len(self.hand)
    
    def get_field_size(self):
        """
        获取场上怪兽数量
        """
        return len(self.field)
    
    def get_traps_count(self):
        """
        获取陷阱卡数量
        """
        return len(self.traps)
    
    def get_deck_size(self):
        """
        获取牌组剩余数量
        """
        return self.deck.get_count()
    
    def get_discard_pile_size(self):
        """
        获取弃牌堆数量
        """
        return len(self.discard_pile)
    
    def get_hp_percentage(self):
        """
        获取生命值百分比
        """
        return self.hp / self.max_hp if self.max_hp > 0 else 0
    
    def get_energy_percentage(self):
        """
        获取能量百分比
        """
        return self.energy / self.max_energy if self.max_energy > 0 else 0
    
    def get_status(self):
        """
        获取角色状态
        """
        return {
            'name': self.name,
            'hp': self.hp,
            'max_hp': self.max_hp,
            'energy': self.energy,
            'max_energy': self.max_energy,
            'is_alive': self.is_alive,
            'hand_size': len(self.hand),
            'field_size': len(self.field),
            'deck_size': self.deck.get_count()
        }
