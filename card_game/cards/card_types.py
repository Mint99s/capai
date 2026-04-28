# -*- coding: utf-8 -*-
"""
卡牌类型和属性定义
"""

from enum import Enum


class CardType(Enum):
    """
    卡牌类型枚举
    """
    MONSTER = 0  # 怪兽卡
    SPELL = 1    # 魔法卡
    TRAP = 2     # 陷阱卡


class Attribute(Enum):
    """
    卡牌属性枚举
    """
    FIRE = 0     # 火属性
    WATER = 1    # 水属性
    EARTH = 2    # 地属性
    WIND = 3     # 风属性
    LIGHT = 4    # 光属性
    DARK = 5     # 暗属性


# 属性克制关系
ATTRIBUTE_ADVANTAGE = {
    Attribute.FIRE: Attribute.WIND,
    Attribute.WIND: Attribute.EARTH,
    Attribute.EARTH: Attribute.WATER,
    Attribute.WATER: Attribute.FIRE,
    Attribute.LIGHT: Attribute.DARK,
    Attribute.DARK: Attribute.LIGHT
}


def get_attribute_color(attribute):
    """
    获取属性对应的颜色
    """
    color_map = {
        Attribute.FIRE: (255, 100, 50),
        Attribute.WATER: (50, 150, 255),
        Attribute.EARTH: (150, 100, 50),
        Attribute.WIND: (100, 200, 150),
        Attribute.LIGHT: (255, 255, 200),
        Attribute.DARK: (80, 50, 120)
    }
    return color_map.get(attribute, (200, 200, 200))


def get_attribute_name(attribute):
    """
    获取属性的中文名称
    """
    name_map = {
        Attribute.FIRE: "炎",
        Attribute.WATER: "水",
        Attribute.EARTH: "地",
        Attribute.WIND: "风",
        Attribute.LIGHT: "光",
        Attribute.DARK: "暗"
    }
    return name_map.get(attribute, "未知")


def get_card_type_name(card_type):
    """
    获取卡牌类型的中文名称
    """
    name_map = {
        CardType.MONSTER: "怪兽",
        CardType.SPELL: "魔法",
        CardType.TRAP: "陷阱"
    }
    return name_map.get(card_type, "未知")


def check_attribute_advantage(attacker_attr, defender_attr):
    """
    检查属性克制关系
    返回: 1 表示攻击方克制防守方, -1 表示防守方克制攻击方, 0 表示无克制
    """
    if ATTRIBUTE_ADVANTAGE.get(attacker_attr) == defender_attr:
        return 1
    elif ATTRIBUTE_ADVANTAGE.get(defender_attr) == attacker_attr:
        return -1
    return 0
