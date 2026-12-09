"""Todas as medidas da batalha são expressas em coordenadas lógicas."""
import pygame

from ui.panel import Panel

LOGICAL_SIZE = (640, 480)
DEFAULT_WINDOW_SIZE = (960, 720)


class BattleLayout:
    def __init__(self):
        self.enemy_rect = pygame.Rect(32, 24, 576, 208)
        self.dialogue_panel = Panel((32, 248, 576, 138), padding=16, border_width=4)
        self.status_rect = pygame.Rect(32, 397, 576, 26)
        # O menu é um painel sem borda visível; os filhos usam sua área interna.
        self.menu_panel = Panel((32, 436, 576, 40))
        self.button_rects = self.menu_panel.row_rects(count=4, gap=32)
