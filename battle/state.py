"""Estados do encontro, compartilhados pelas regras e pela interface."""

from enum import Enum, auto


class BattleState(Enum):
    """Define qual ação recebe entrada; vitória e derrota encerram o encontro."""

    PLAYER_MENU = auto()
    PLAYER_ATTACK = auto()
    ATTACK_RESULT = auto()
    ENEMY_ATTACK = auto()
    DEFEAT = auto()
    ACT_INPUT = auto()
    ACT_WAITING = auto()
    ACT_RESPONSE = auto()
    ITEM_MENU = auto()
    MERCY_MENU = auto()
    VICTORY = auto()
