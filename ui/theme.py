"""Cores e fontes compartilhadas pela interface."""
import pygame

from AppPaths import resource_path

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
ORANGE = (255, 153, 0)
YELLOW = (255, 255, 0)
RED = (255, 32, 48)
MUTED = (140, 140, 140)
DARK = (38, 38, 38)


class FontBook:
    def __init__(self):
        self._fonts = {}

    def get(self, size):
        if size not in self._fonts:
            path = resource_path("determination.ttf")
            self._fonts[size] = pygame.font.Font(str(path) if path.is_file() else None, size)
        return self._fonts[size]
