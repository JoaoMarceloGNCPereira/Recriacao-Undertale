"""A interface descreve a ação escolhida; GameApp decide como executá-la."""

from dataclasses import dataclass
from enum import StrEnum


class MenuAction(StrEnum):
    """Opções nomeadas dos menus, independentes da ordem dos botões."""

    START_GAME = "start_game"
    OPEN_SETTINGS = "open_settings"
    RETURN_TO_TITLE = "return_to_title"
    SELECT_ENEMY = "select_enemy"
    ADJUST_MUSIC_VOLUME = "adjust_music_volume"
    ADJUST_EFFECTS_VOLUME = "adjust_effects_volume"
    CHANGE_WINDOW_SIZE = "change_window_size"


@dataclass
class MenuCommand:
    """Dados de uma confirmação, sem depender da posição do botão na lista.

    adjustment vale -1 para diminuir e +1 para aumentar. enemy_key só é usado
    quando a ação é SELECT_ENEMY. dataclass escreve o construtor desses campos.
    """

    action: MenuAction
    adjustment: int = 1
    enemy_key: str | None = None
