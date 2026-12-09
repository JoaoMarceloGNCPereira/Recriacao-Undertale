"""Adapta uma tela lógica à janela e converte as coordenadas do mouse."""

import pygame

from ui import theme
from ui.layout import LOGICAL_SIZE


class Viewport:
    """Escala proporcional e faixas externas; não reorganiza o layout lógico."""

    def __init__(self, window_size, logical_size=LOGICAL_SIZE):
        self.logical_size = logical_size
        self.canvas = pygame.Surface(logical_size)
        self.resize(window_size)

    def resize(self, window_size):
        """Recalcula escala e faixas externas, preservando a proporção lógica."""
        width, height = window_size
        scale = min(width / self.logical_size[0], height / self.logical_size[1])
        size = (
            max(1, int(self.logical_size[0] * scale)),
            max(1, int(self.logical_size[1] * scale)),
        )
        self.display_rect = pygame.Rect(0, 0, *size)
        self.display_rect.center = (width // 2, height // 2)

    def to_logical(self, position):
        """Converte janela → jogo; None indica que o mouse está nas faixas externas."""
        if not self.display_rect.collidepoint(position):
            return None  # As faixas externas não recebem cliques do jogo.
        return (
            (position[0] - self.display_rect.x)
            * self.logical_size[0]
            / self.display_rect.width,
            (position[1] - self.display_rect.y)
            * self.logical_size[1]
            / self.display_rect.height,
        )

    def present(self, window):
        """Amplia a tela lógica, centraliza na janela e publica o frame."""
        window.fill(theme.BLACK)
        # Nearest-neighbor preserva bordas duras da fonte e da futura pixel art.
        scaled = pygame.transform.scale(self.canvas, self.display_rect.size)
        window.blit(scaled, self.display_rect)
        pygame.display.flip()
