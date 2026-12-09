"""Uma região retangular com conteúdo, espaçamento e borda opcionais."""

import pygame

from ui import theme


class Panel:
    """Container geométrico. Não decide navegação nem regras dos filhos."""

    def __init__(self, rect, padding=0, border_width=0, border_color=theme.WHITE):
        self.rect = pygame.Rect(rect)
        self.padding = padding
        self.border_width = border_width
        self.border_color = border_color

    @property
    def content_rect(self):
        """Área interna após descontar padding e borda em todos os lados."""
        inset = self.padding + self.border_width
        return self.rect.inflate(-2 * inset, -2 * inset)

    def row_rects(self, count, gap):
        """Distribui células igualmente dentro do conteúdo, como uma linha flex."""
        area = self.content_rect
        if count < 1 or gap < 0 or area.width < gap * (count - 1) + count:
            raise ValueError("A linha precisa de espaço para todas as células.")
        available = area.width - gap * (count - 1)
        # Divisão inteira mantém as bordas no grid de pixels, sem acumular erro.
        return [
            pygame.Rect(
                area.x + i * available // count + i * gap,
                area.y,
                (i + 1) * available // count - i * available // count,
                area.height,
            )
            for i in range(count)
        ]

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        pygame.draw.rect(surface, theme.BLACK, self.rect)
        if self.border_width:
            pygame.draw.rect(surface, self.border_color, self.rect, self.border_width)
