"""Cores e fontes compartilhadas pela interface."""

import pygame

from app_paths import resource_path

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
ORANGE = (255, 153, 0)
YELLOW = (255, 255, 0)
RED = (255, 32, 48)
MUTED = (140, 140, 140)
DARK = (38, 38, 38)
MERCY_READY = (0, 255, 170)
BUTTON_FLASH = (70, 210, 255)
SUCCESS_FLASH = (35, 110, 65)
ERROR_FLASH = (130, 35, 45)
WORD_SPACING = 3  # Pixels extras em cada espaço, além do espaço da própria fonte.


def measure_text(font, text):
    """Mede a largura incluindo o espaço adicional entre palavras."""
    return sum(font.size(word)[0] for word in text.split(" ")) + text.count(" ") * (
        font.size(" ")[0] + WORD_SPACING
    )


def draw_spaced_text(surface, font, text, position, color=WHITE):
    """Desenha usando o mesmo espaçamento extra da quebra de linhas."""
    x, y = position
    for word in text.split(" "):
        surface.blit(font.render(word, False, color), (x, y))
        x += font.size(word)[0] + font.size(" ")[0] + WORD_SPACING


class FontCache:
    """Carrega uma fonte por tamanho e reaproveita o objeto nos frames seguintes."""

    def __init__(self):
        self._fonts = {}

    def get_font(self, size):
        """Carrega uma fonte por tamanho e reutiliza o objeto nos próximos frames."""
        if size not in self._fonts:
            path = resource_path("determination.ttf")
            self._fonts[size] = pygame.font.Font(
                str(path) if path.is_file() else None, size
            )
        return self._fonts[size]
