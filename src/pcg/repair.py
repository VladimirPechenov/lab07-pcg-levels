"""Соединение пещер клеточного автомата Г-образными коридорами."""

from . import FLOOR
from .cellular import generate as raw_generate
from .validator import components


def connect_components(grid):
    """Возвращает копию карты с коридорами между исходными компонентами пола."""
    result = grid.copy()
    groups = components(result)
    if not groups:
        # Для карты из одних стен открываем внутреннюю область, сохраняя рамку.
        result[1:-1, 1:-1] = FLOOR
        return result
    # Опора — первая клетка самой большой компоненты. При равенстве берётся первая из найденных.
    anchor = max(groups, key=len)[0]
    for group in groups:
        y1, x1 = anchor
        y2, x2 = group[0]
        # Сначала по горизонтали до столбца x2, затем по вертикали до строки y2.
        # Меняем только в сторону пола, соединяя группы и сохраняя их прежние клетки.
        result[y1, min(x1, x2) : max(x1, x2) + 1] = FLOOR
        result[min(y1, y2) : max(y1, y2) + 1, x2] = FLOOR
    return result


def generate(**kwargs):
    """Передаёт параметры исходному автомату и восстанавливает связность его карты."""
    return connect_components(raw_generate(**kwargs))
