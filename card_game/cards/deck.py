# -*- coding: utf-8 -*-
"""
牌组类
"""

import random
from typing import List
from .card import Card, MonsterCard, SpellCard, TrapCard
from .card_types import Attribute, CardType
from config import MAX_DECK_SIZE


class Deck:
    """
    牌组类
    """
    
    def __init__(self, cards=None):
        """
        初始化牌组
        
        参数:
            cards: 初始卡牌列表 (可选)
        """
        self.cards: List[Card] = cards if cards else []
        self.shuffle()
    
    def shuffle(self):
        """
        洗牌
        """
        random.shuffle(self.cards)
    
    def draw(self, count=1):
        """
        抽牌
        
        参数:
            count: 抽取数量
            
        返回:
            抽取的卡牌列表
        """
        drawn = []
        for _ in range(count):
            if self.cards:
                drawn.append(self.cards.pop(0))
            else:
                break
        return drawn
    
    def add_card(self, card):
        """
        添加卡牌到牌组
        
        参数:
            card: 要添加的卡牌
        """
        if len(self.cards) < MAX_DECK_SIZE:
            self.cards.append(card)
            return True
        return False
    
    def remove_card(self, card):
        """
        从牌组移除卡牌
        
        参数:
            card: 要移除的卡牌
        """
        if card in self.cards:
            self.cards.remove(card)
            return True
        return False
    
    def get_count(self):
        """
        获取牌组剩余卡牌数量
        """
        return len(self.cards)
    
    def is_empty(self):
        """
        检查牌组是否为空
        """
        return len(self.cards) == 0
    
    def get_all_cards(self):
        """
        获取所有卡牌（用于查看）
        """
        return self.cards.copy()


def create_standard_deck(is_player=True):
    """
    创建标准牌组
    
    参数:
        is_player: 是否为玩家牌组（影响卡牌强度）
        
    返回:
        Deck对象
    """
    cards = []
    
    # 根据是玩家还是敌人调整卡牌强度
    if is_player:
        attack_modifier = 1
        defense_modifier = 1
    else:
        attack_modifier = 0.9
        defense_modifier = 0.9
    
    # 怪兽卡 (15张)
    monster_data = [
        # 低级怪兽 (4星)
        ("火焰剑士", 2, int(1800 * attack_modifier), int(1600 * defense_modifier), Attribute.FIRE, 4, "攻击力1800的火焰战士"),
        ("水之精灵", 2, int(1600 * attack_modifier), int(1800 * defense_modifier), Attribute.WATER, 4, "防御力1800的水之精灵"),
        ("岩石巨人", 2, int(1500 * attack_modifier), int(2000 * defense_modifier), Attribute.EARTH, 4, "高防御的岩石怪兽"),
        ("疾风骑士", 2, int(1900 * attack_modifier), int(1300 * defense_modifier), Attribute.WIND, 4, "高攻击力的疾风骑士"),
        ("光明天使", 2, int(1700 * attack_modifier), int(1700 * defense_modifier), Attribute.LIGHT, 4, "平衡型光属性怪兽"),
        ("暗影刺客", 2, int(2000 * attack_modifier), int(1200 * defense_modifier), Attribute.DARK, 4, "高攻击力的暗属性刺客"),
        
        # 中级怪兽 (5-6星)
        ("炎龙", 4, int(2400 * attack_modifier), int(1800 * defense_modifier), Attribute.FIRE, 6, "强大的火焰龙"),
        ("海神", 4, int(2200 * attack_modifier), int(2200 * defense_modifier), Attribute.WATER, 6, "平衡型水属性怪兽"),
        ("大地之王", 4, int(2000 * attack_modifier), int(2600 * defense_modifier), Attribute.EARTH, 6, "超高防御的大地怪兽"),
        ("风暴使者", 4, int(2500 * attack_modifier), int(1600 * defense_modifier), Attribute.WIND, 6, "超高攻击力的风属性怪兽"),
        
        # 高级怪兽 (7-8星)
        ("炎狱魔王", 6, int(3000 * attack_modifier), int(2500 * defense_modifier), Attribute.FIRE, 8, "强大的炎狱魔王"),
        ("深海龙王", 6, int(2800 * attack_modifier), int(2800 * defense_modifier), Attribute.WATER, 8, "平衡型高级水属性怪兽"),
        ("岩石泰坦", 6, int(2600 * attack_modifier), int(3200 * defense_modifier), Attribute.EARTH, 8, "超高防御的岩石泰坦"),
        ("光翼神龙", 6, int(3200 * attack_modifier), int(2200 * defense_modifier), Attribute.LIGHT, 8, "超高攻击力的光翼神龙"),
        ("暗黑骑士", 6, int(3100 * attack_modifier), int(2400 * defense_modifier), Attribute.DARK, 8, "强大的暗黑骑士"),
    ]
    
    for i, data in enumerate(monster_data):
        card = MonsterCard(
            card_id=f"monster_{i:02d}",
            name=data[0],
            cost=data[1],
            attack=data[2],
            defense=data[3],
            attribute=data[4],
            level=data[5],
            description=data[6]
        )
        cards.append(card)
    
    # 魔法卡 (10张)
    spell_data = [
        ("火球术", 2, "damage", 1500, "enemy", "对敌人造成1500点伤害"),
        ("治愈之光", 2, "heal", 2000, "player", "恢复2000点生命值"),
        ("闪电链", 3, "damage", 2500, "enemy", "对敌人造成2500点伤害"),
        ("抽卡术", 1, "draw", 2, "self", "抽取2张卡牌"),
        ("能量充能", 1, "energy", 3, "player", "恢复3点能量"),
        ("力量增幅", 3, "buff", 500, "all_monsters", "所有己方怪兽攻击力+500"),
        ("弱化诅咒", 3, "debuff", 500, "enemy_monsters", "所有敌方怪兽攻击力-500"),
        ("神圣治愈", 4, "heal", 4000, "player", "恢复4000点生命值"),
        ("烈焰风暴", 5, "damage", 4000, "enemy", "对敌人造成4000点伤害"),
        ("命运抽卡", 2, "draw", 3, "self", "抽取3张卡牌"),
    ]
    
    for i, data in enumerate(spell_data):
        card = SpellCard(
            card_id=f"spell_{i:02d}",
            name=data[0],
            cost=data[1],
            effect_type=data[2],
            effect_value=data[3],
            target_type=data[4],
            description=data[5]
        )
        cards.append(card)
    
    # 陷阱卡 (5张)
    trap_data = [
        ("攻击无效", 2, "on_attack", "negate_attack", 0, "无效一次敌方攻击"),
        ("反击陷阱", 2, "on_damage", "damage", 1000, "受到伤害时对敌人造成1000点伤害"),
        ("破坏陷阱", 3, "on_attack", "destroy_monster", 0, "敌方攻击时破坏其一只怪兽"),
        ("治愈陷阱", 2, "on_damage", "heal", 1500, "受到伤害时恢复1500点生命值"),
        ("抽卡陷阱", 1, "on_turn_end", "draw", 2, "回合结束时抽取2张卡牌"),
    ]
    
    for i, data in enumerate(trap_data):
        card = TrapCard(
            card_id=f"trap_{i:02d}",
            name=data[0],
            cost=data[1],
            trigger_condition=data[2],
            effect_type=data[3],
            effect_value=data[4],
            description=data[5]
        )
        cards.append(card)
    
    return Deck(cards)
