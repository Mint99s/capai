# -*- coding: utf-8 -*-
"""
敌人类
包含简单的AI逻辑
"""

import random
from .character import Character
from cards.deck import create_standard_deck
from cards.card import MonsterCard, SpellCard, TrapCard
from config import (
    ENEMY_MAX_HP, ENEMY_MAX_ENERGY, ENEMY_STARTING_ENERGY, 
    ENEMY_ENERGY_PER_TURN
)


class Enemy(Character):
    """
    敌人类
    """
    
    def __init__(self, name="敌人", deck=None, difficulty=1):
        """
        初始化敌人
        
        参数:
            name: 敌人名称
            deck: 牌组 (可选)
            difficulty: 难度等级 (1-3)
        """
        # 如果没有提供牌组，创建标准牌组
        if deck is None:
            deck = create_standard_deck(is_player=False)
        
        super().__init__(
            name=name,
            max_hp=ENEMY_MAX_HP,
            max_energy=ENEMY_MAX_ENERGY,
            starting_energy=ENEMY_STARTING_ENERGY,
            energy_per_turn=ENEMY_ENERGY_PER_TURN,
            deck=deck
        )
        
        self.difficulty = difficulty
        self.ai_state = 'idle'
        self.action_delay = 0
    
    def take_turn(self, game_state):
        """
        执行敌人回合
        AI会自动决定出牌和攻击
        """
        # 开始回合
        self.start_turn()
        
        # 抽一张牌
        self.draw_cards(1)
        
        # 执行AI行动
        self.execute_ai_actions(game_state)
    
    def execute_ai_actions(self, game_state):
        """
        执行AI行动
        """
        # 1. 首先尝试放置陷阱卡
        self.play_trap_cards(game_state)
        
        # 2. 然后尝试使用魔法卡
        self.play_spell_cards(game_state)
        
        # 3. 然后尝试召唤怪兽
        self.summon_monsters(game_state)
        
        # 4. 最后进行攻击
        self.attack_with_monsters(game_state)
    
    def play_trap_cards(self, game_state):
        """
        AI放置陷阱卡
        """
        # 找出可以放置的陷阱卡
        playable_traps = [card for card in self.hand 
                          if isinstance(card, TrapCard) and self.can_play_card(card)]
        
        # 根据难度决定放置多少陷阱
        traps_to_play = min(len(playable_traps), self.difficulty)
        
        # 随机选择并放置
        for _ in range(traps_to_play):
            if playable_traps:
                # 优先选择高费用的陷阱
                playable_traps.sort(key=lambda c: c.cost, reverse=True)
                trap = playable_traps.pop(0)
                trap.play(game_state)
    
    def play_spell_cards(self, game_state):
        """
        AI使用魔法卡
        """
        # 找出可以使用的魔法卡
        playable_spells = [card for card in self.hand 
                          if isinstance(card, SpellCard) and self.can_play_card(card)]
        
        # 排序策略
        # 1. 优先使用抽卡和能量卡
        # 2. 然后使用伤害卡
        # 3. 最后使用治愈和增益卡
        
        draw_spells = [s for s in playable_spells if s.effect_type in ['draw', 'energy']]
        damage_spells = [s for s in playable_spells if s.effect_type == 'damage']
        other_spells = [s for s in playable_spells if s not in draw_spells + damage_spells]
        
        # 根据难度决定使用多少
        spells_to_play = min(len(playable_spells), self.difficulty + 1)
        played = 0
        
        # 先使用抽卡和能量卡
        for spell in draw_spells:
            if played >= spells_to_play:
                break
            if self.can_play_card(spell):
                spell.play(game_state)
                played += 1
        
        # 然后使用伤害卡
        for spell in damage_spells:
            if played >= spells_to_play:
                break
            if self.can_play_card(spell):
                spell.play(game_state)
                played += 1
        
        # 最后使用其他卡
        for spell in other_spells:
            if played >= spells_to_play:
                break
            if self.can_play_card(spell):
                spell.play(game_state)
                played += 1
    
    def summon_monsters(self, game_state):
        """
        AI召唤怪兽
        """
        # 找出可以召唤的怪兽卡
        playable_monsters = [card for card in self.hand 
                           if isinstance(card, MonsterCard) and self.can_play_card(card)]
        
        # 场上最多5只怪兽
        slots_available = 5 - len(self.field)
        
        if slots_available <= 0 or not playable_monsters:
            return
        
        # 排序策略
        # 1. 优先召唤高攻击力的怪兽
        # 2. 其次考虑属性克制
        # 3. 最后考虑等级
        
        # 简单排序：按攻击力降序
        playable_monsters.sort(key=lambda m: m.attack, reverse=True)
        
        # 根据难度召唤
        monsters_to_summon = min(slots_available, len(playable_monsters), self.difficulty + 1)
        
        for i in range(monsters_to_summon):
            monster = playable_monsters[i]
            if self.can_play_card(monster):
                monster.play(game_state)
    
    def attack_with_monsters(self, game_state):
        """
        AI用怪兽攻击
        """
        # 找出可以攻击的怪兽
        attackable_monsters = [m for m in self.field 
                              if m.can_attack and not m.attacked_this_turn]
        
        if not attackable_monsters:
            return
        
        # 获取玩家的场上怪兽
        player_monsters = game_state.player.field
        
        # 攻击策略
        for monster in attackable_monsters:
            if player_monsters:
                # 场上有怪兽，优先攻击
                # 策略：
                # 1. 优先攻击可以消灭的怪兽
                # 2. 其次攻击攻击力最低的怪兽
                # 3. 考虑属性克制
                
                # 找出可以一击消灭的怪兽
                killable = [pm for pm in player_monsters if monster.attack > pm.defense]
                
                if killable:
                    # 按防御力升序排序，优先攻击最弱的
                    killable.sort(key=lambda pm: pm.defense)
                    target = killable[0]
                else:
                    # 无法一击消灭，选择攻击力最低的
                    player_monsters.sort(key=lambda pm: pm.attack)
                    target = player_monsters[0]
                
                # 执行攻击
                game_state.execute_attack(monster, target)
                monster.attacked_this_turn = True
            else:
                # 场上没有怪兽，直接攻击玩家
                game_state.execute_attack(monster, None)
                monster.attacked_this_turn = True
    
    def end_turn(self, game_state):
        """
        结束回合
        """
        # 触发回合结束的陷阱
        for trap in self.traps[:]:
            if trap.can_trigger('on_turn_end'):
                trap.trigger(game_state)
    
    def react_to_damage(self, game_state, damage):
        """
        对受到伤害的反应
        触发相关陷阱
        """
        for trap in self.traps[:]:
            if trap.can_trigger('on_damage'):
                trap.trigger(game_state)
    
    def react_to_attack(self, game_state, attacker):
        """
        对攻击的反应
        触发相关陷阱
        """
        for trap in self.traps[:]:
            if trap.can_trigger('on_attack'):
                trap.trigger(game_state)
