"""Valores compartilhados de execução; não contém regras de combate."""

from enum import StrEnum


class Scene(StrEnum):
    """Telas gerais. BattleState representa apenas os estados dentro da batalha."""

    TITLE = "title"
    SETTINGS = "settings"
    ENEMY_SELECTION = "enemies"
    BATTLE = "battle"


GAME_TITLE = "TITULO PROVISORIO"
WINDOW_SIZES = [(640, 480), (960, 720), (1280, 720), (1280, 960)]
VOLUME_STEP = 0.05
TARGET_FPS = 60
WINDOW_BOTTOM_MARGIN = 64
AUDIO_SAMPLE_RATE = 44100
AUDIO_SAMPLE_FORMAT = -16
AUDIO_CHANNELS = 2
AUDIO_BUFFER_SIZE = 512
