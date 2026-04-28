# -*- coding: utf-8 -*-
"""
游戏状态定义
"""

from enum import Enum


class GameState(Enum):
    """
    游戏状态枚举
    """
    MENU = 0           # 主菜单
    HELP = 1           # 帮助界面
    PLAYING = 2        # 游戏中
    PLAYER_TURN = 3    # 玩家回合
    ENEMY_TURN = 4     # 敌人回合
    GAME_OVER = 5      # 游戏结束
    VICTORY = 6        # 胜利
    DEFEAT = 7         # 失败


class TurnPhase(Enum):
    """
    回合阶段枚举
    """
    DRAW = 0           # 抽牌阶段
    MAIN = 1           # 主要阶段
    BATTLE = 2         # 战斗阶段
    END = 3            # 结束阶段


class BattleResult:
    """
    战斗结果类
    """
    
    def __init__(self):
        """
        初始化战斗结果
        """
        self.damage_to_attacker = 0
        self.damage_to_defender = 0
        self.attacker_destroyed = False
        self.defender_destroyed = False
        self.attribute_advantage = 0  # 1:攻击方克制, -1:防守方克制, 0:无克制
    
    def to_dict(self):
        """
        转换为字典
        """
        return {
            'damage_to_attacker': self.damage_to_attacker,
            'damage_to_defender': self.damage_to_defender,
            'attacker_destroyed': self.attacker_destroyed,
            'defender_destroyed': self.defender_destroyed,
            'attribute_advantage': self.attribute_advantage
        }
