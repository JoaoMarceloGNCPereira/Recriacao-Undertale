"""Botão com uma única geometria para desenho e interação."""

import pygame

from ui import theme
from ui.panel import Panel


def draw_heart(surface, position, color=theme.RED, size=14):
    """Desenha o marcador geométrico do menu com escala proporcional."""
    x, y = position
    points = [
        (0, 2),
        (2, 0),
        (4, 0),
        (6, 2),
        (8, 0),
        (10, 0),
        (12, 2),
        (12, 6),
        (6, 12),
        (0, 6),
    ]
    pygame.draw.polygon(
        surface,
        color,
        [(round(x + px * size / 12), round(y + py * size / 12)) for px, py in points],
    )


class Button:
    """Região de ação com o mesmo retângulo para desenho e detecção do mouse."""

    def __init__(self, label, rect):
        self.label = label
        self.panel = Panel(rect, padding=7, border_width=2, border_color=theme.ORANGE)
        self.flash_time = 0

    def flash(self):
        """Inicia um destaque temporário; update() controla seu término."""
        self.flash_time = 0.18

    def update(self, dt):
        """Avança timers e movimento usando dt em segundos, sem bloquear os eventos."""
        self.flash_time = max(0, self.flash_time - dt)

    @property
    def rect(self):
        """Geometria compartilhada pelo desenho e pelo teste de clique."""
        return self.panel.rect

    def contains(self, position):
        """Testa o mouse em coordenadas lógicas; None indica posição externa."""
        return position is not None and self.rect.collidepoint(position)

    def draw(self, surface, fonts, selected=False, available=False):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        color = (
            theme.MERCY_READY
            if available
            else (theme.YELLOW if selected else theme.ORANGE)
        )
        if self.flash_time > 0:
            color = theme.BUTTON_FLASH
        self.panel.border_color = color
        self.panel.draw(surface)
        area = self.panel.content_rect
        # Espaço reservado ao coração, inclusive nos botões não selecionados.
        label = fonts.get_font(26).render(self.label, False, color)
        surface.blit(label, label.get_rect(center=(area.centerx + 8, area.centery)))
        if selected:
            draw_heart(surface, (area.left, area.centery - 6), size=12)
