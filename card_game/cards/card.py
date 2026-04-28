# -*- coding: utf-8 -*-
"""
卡牌类定义
"""

import pygame
from abc import ABC, abstractmethod
from .card_types import CardType, Attribute, get_attribute_color, get_attribute_name
from config import CARD_WIDTH, CARD_HEIGHT


class Card(ABC):
    """
    卡牌基础抽象类
    """
    
    def __init__(self, card_id, name, card_type, cost, description, image=None):
        """
        初始化卡牌
        
        参数:
            card_id: 卡牌ID
            name: 卡牌名称
            card_type: 卡牌类型 (CardType枚举)
            cost: 能量消耗
            description: 卡牌描述
            image: 卡牌图片 (可选)
        """
        self.card_id = card_id
        self.name = name
        self.card_type = card_type
        self.cost = cost
        self.description = description
        self.image = image
        self.selected = False
        self.position = (0, 0)
        self.original_position = (0, 0)
        self.scale = 1.0
        
        # 碰撞矩形
        self.rect = pygame.Rect(0, 0, int(CARD_WIDTH * self.scale), int(CARD_HEIGHT * self.scale))
    
    @abstractmethod
    def play(self, game_state):
        """
        播放卡牌效果
        """
        pass
    
    def can_play(self, player):
        """
        检查是否可以播放此卡牌
        """
        return player.energy >= self.cost
    
    def draw(self, surface, position=None):
        """
        绘制卡牌
        """
        if position:
            self.position = position
        
        x, y = self.position
        width = int(CARD_WIDTH * self.scale)
        height = int(CARD_HEIGHT * self.scale)
        
        # 更新碰撞矩形
        self.rect = pygame.Rect(x, y, width, height)
        
        # 绘制卡牌
        if self.image:
            # 缩放图片
            scaled_image = pygame.transform.scale(self.image, (width, height))
            surface.blit(scaled_image, (x, y))
        
        # 如果被选中，绘制高亮边框
        if self.selected:
            pygame.draw.rect(surface, (255, 255, 0), (x-3, y-3, width+6, height+6), 4)
    
    def is_clicked(self, pos):
        """
        检查是否被点击
        """
        return self.rect.collidepoint(pos)
    
    def set_position(self, x, y):
        """
        设置卡牌位置
        """
        self.position = (x, y)
        self.original_position = (x, y)
        self.rect = pygame.Rect(x, y, int(CARD_WIDTH * self.scale), int(CARD_HEIGHT * self.scale))
    
    def set_scale(self, scale):
        """
        设置卡牌缩放比例
        """
        self.scale = scale
        self.rect = pygame.Rect(self.position[0], self.position[1], 
                                int(CARD_WIDTH * self.scale), int(CARD_HEIGHT * self.scale))
    
    def get_info(self):
        """
        获取卡牌信息
        """
        return {
            'id': self.card_id,
            'name': self.name,
            'type': self.card_type,
            'cost': self.cost,
            'description': self.description
        }


class MonsterCard(Card):
    """
    怪兽卡类
    """
    
    def __init__(self, card_id, name, cost, attack, defense, attribute, 
                 level=4, description="", image=None):
        """
        初始化怪兽卡
        
        参数:
            card_id: 卡牌ID
            name: 卡牌名称
            cost: 能量消耗
            attack: 攻击力
            defense: 防御力
            attribute: 属性 (Attribute枚举)
            level: 等级 (1-12)
            description: 卡牌描述
            image: 卡牌图片
        """
        super().__init__(card_id, name, CardType.MONSTER, cost, description, image)
        
        self.attack = attack
        self.defense = defense
        self.attribute = attribute
        self.level = level
        
        # 战斗相关
        self.can_attack = False
        self.attacked_this_turn = False
    
    def play(self, game_state):
        """
        播放怪兽卡 - 召唤到场上
        """
        player = game_state.player
        
        # 检查能量
        if player.energy < self.cost:
            return False
        
        # 检查场上是否有空位
        if len(player.field) >= 5:
            return False
        
        # 消耗能量
        player.energy -= self.cost
        
        # 从手牌移到场上
        if self in player.hand:
            player.hand.remove(self)
        player.field.append(self)
        
        # 刚召唤的怪兽本回合不能攻击
        self.can_attack = False
        self.attacked_this_turn = False
        
        return True
    
    def activate_attack(self):
        """
        激活攻击能力（新回合开始时调用）
        """
        self.can_attack = True
        self.attacked_this_turn = False
    
    def get_info(self):
        """
        获取怪兽卡信息
        """
        info = super().get_info()
        info.update({
            'attack': self.attack,
            'defense': self.defense,
            'attribute': self.attribute,
            'level': self.level,
            'can_attack': self.can_attack
        })
        return info
    
    def get_attribute_color(self):
        """
        获取属性颜色
        """
        return get_attribute_color(self.attribute)
    
    def get_attribute_name(self):
        """
        获取属性名称
        """
        return get_attribute_name(self.attribute)


class SpellCard(Card):
    """
    魔法卡类
    """
    
    def __init__(self, card_id, name, cost, effect_type, effect_value, 
                 target_type, description="", image=None):
        """
        初始化魔法卡
        
        参数:
            card_id: 卡牌ID
            name: 卡牌名称
            cost: 能量消耗
            effect_type: 效果类型 ('damage', 'heal', 'draw', 'buff', 'debuff'等)
            effect_value: 效果值
            target_type: 目标类型 ('player', 'enemy', 'self', 'all_enemies'等)
            description: 卡牌描述
            image: 卡牌图片
        """
        super().__init__(card_id, name, CardType.SPELL, cost, description, image)
        
        self.effect_type = effect_type
        self.effect_value = effect_value
        self.target_type = target_type
    
    def play(self, game_state):
        """
        播放魔法卡效果
        """
        player = game_state.player
        enemy = game_state.enemy
        
        # 检查能量
        if player.energy < self.cost:
            return False
        
        # 消耗能量
        player.energy -= self.cost
        
        # 从手牌移除
        if self in player.hand:
            player.hand.remove(self)
        
        # 应用效果
        self.apply_effect(player, enemy, game_state)
        
        # 添加到弃牌堆
        player.discard_pile.append(self)
        
        return True
    
    def apply_effect(self, player, enemy, game_state):
        """
        应用魔法卡效果
        """
        if self.effect_type == 'damage':
            # 造成伤害
            if self.target_type == 'enemy':
                enemy.take_damage(self.effect_value)
            elif self.target_type == 'all_enemies':
                enemy.take_damage(self.effect_value)
                
        elif self.effect_type == 'heal':
            # 恢复生命值
            if self.target_type == 'player':
                player.heal(self.effect_value)
            elif self.target_type == 'self':
                player.heal(self.effect_value)
                
        elif self.effect_type == 'draw':
            # 抽牌
            game_state.draw_cards(self.effect_value)
            
        elif self.effect_type == 'energy':
            # 增加能量
            if self.target_type == 'player':
                player.energy = min(player.energy + self.effect_value, player.max_energy)
                
        elif self.effect_type == 'buff':
            # 增益效果（增加攻击力）
            if self.target_type == 'all_monsters' and player.field:
                for monster in player.field:
                    monster.attack += self.effect_value
                    
        elif self.effect_type == 'debuff':
            # 减益效果（减少攻击力）
            if self.target_type == 'enemy_monsters' and enemy.field:
                for monster in enemy.field:
                    monster.attack = max(0, monster.attack - self.effect_value)
    
    def get_info(self):
        """
        获取魔法卡信息
        """
        info = super().get_info()
        info.update({
            'effect_type': self.effect_type,
            'effect_value': self.effect_value,
            'target_type': self.target_type
        })
        return info


class TrapCard(Card):
    """
    陷阱卡类
    """
    
    def __init__(self, card_id, name, cost, trigger_condition, effect_type, 
                 effect_value, description="", image=None):
        """
        初始化陷阱卡
        
        参数:
            card_id: 卡牌ID
            name: 卡牌名称
            cost: 能量消耗
            trigger_condition: 触发条件 ('on_attack', 'on_damage', 'on_turn_end'等)
            effect_type: 效果类型
            effect_value: 效果值
            description: 卡牌描述
            image: 卡牌图片
        """
        super().__init__(card_id, name, CardType.TRAP, cost, description, image)
        
        self.trigger_condition = trigger_condition
        self.effect_type = effect_type
        self.effect_value = effect_value
        self.is_set = False
        self.owner = None
    
    def play(self, game_state):
        """
        放置陷阱卡
        """
        player = game_state.player
        
        # 检查能量
        if player.energy < self.cost:
            return False
        
        # 检查是否已经放置过
        if self in player.traps:
            return False
        
        # 消耗能量
        player.energy -= self.cost
        
        # 从手牌移除
        if self in player.hand:
            player.hand.remove(self)
        
        # 放置到陷阱区
        self.is_set = True
        self.owner = player
        player.traps.append(self)
        
        return True
    
    def trigger(self, game_state):
        """
        触发陷阱效果
        """
        if not self.is_set:
            return False
        
        player = self.owner
        enemy = game_state.enemy if player == game_state.player else game_state.player
        
        # 应用效果
        self.apply_effect(player, enemy, game_state)
        
        # 从陷阱区移除并添加到弃牌堆
        if self in player.traps:
            player.traps.remove(self)
        player.discard_pile.append(self)
        self.is_set = False
        
        return True
    
    def apply_effect(self, player, enemy, game_state):
        """
        应用陷阱效果
        """
        if self.effect_type == 'damage':
            # 造成伤害
            enemy.take_damage(self.effect_value)
            
        elif self.effect_type == 'negate_attack':
            # 无效攻击
            # 这个效果需要在战斗系统中处理
            pass
            
        elif self.effect_type == 'destroy_monster':
            # 破坏敌方怪兽
            if enemy.field:
                # 破坏攻击力最高的怪兽
                enemy.field.sort(key=lambda m: m.attack, reverse=True)
                destroyed = enemy.field.pop(0)
                enemy.discard_pile.append(destroyed)
                
        elif self.effect_type == 'heal':
            # 恢复生命值
            player.heal(self.effect_value)
            
        elif self.effect_type == 'draw':
            # 抽牌
            game_state.draw_cards(self.effect_value, player)
    
    def can_trigger(self, condition):
        """
        检查是否可以触发
        """
        return self.is_set and self.trigger_condition == condition
    
    def get_info(self):
        """
        获取陷阱卡信息
        """
        info = super().get_info()
        info.update({
            'trigger_condition': self.trigger_condition,
            'effect_type': self.effect_type,
            'effect_value': self.effect_value,
            'is_set': self.is_set
        })
        return info
