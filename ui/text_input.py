"""Entrada de uma linha: texto por eventos, Backspace e Enter, como um terminal."""

import pygame

from ui import theme


class TextInput:
    """Uma linha com edição no final. Só recebe eventos quando o ACT tem foco."""

    def __init__(self, rect, font, max_length=300):
        self.rect = pygame.Rect(rect)
        self.font = font
        self.max_length = max_length
        self.text = ""
        self.cursor_time = 0

    def clear(self):
        """Descarta o conteúdo anterior e reinicia seus timers de apresentação."""
        self.text = ""
        self.cursor_time = 0

    def handle_event(self, event):
        """Retorna uma mensagem não vazia ao confirmar; demais eventos retornam None."""
        if event.type == pygame.TEXTINPUT:
            incoming = "".join(
                character for character in event.text if character.isprintable()
            )
            self.text = (self.text + incoming)[: self.max_length]
            self.cursor_time = 0
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
                self.cursor_time = 0
            elif event.key == pygame.K_RETURN and not getattr(event, "repeat", False):
                return self.text.strip() or None
        return None

    def update(self, dt):
        """Atualiza o piscar do cursor em um ciclo de um segundo."""
        self.cursor_time = (self.cursor_time + dt) % 1

    def draw(self, surface, enabled=True):
        """Mostra o final do texto que cabe no campo e preserva o rascunho completo."""
        color = theme.YELLOW if enabled else theme.MUTED
        pygame.draw.rect(surface, theme.BLACK, self.rect)
        pygame.draw.rect(surface, color, self.rect, 1)
        previous_clip = surface.get_clip()
        surface.set_clip(self.rect.inflate(-8, -4).clip(previous_clip))
        y = self.rect.centery - self.font.get_height() // 2
        surface.blit(self.font.render(">", False, color), (self.rect.x + 8, y))
        x = self.rect.x + 28
        display_text = self.text
        # Mostra o final da mensagem quando ela é maior que a barra.
        while (
            display_text
            and theme.measure_text(self.font, display_text) > self.rect.right - x - 12
        ):
            display_text = display_text[1:]
        if not self.text and enabled:
            theme.draw_spaced_text(
                surface, self.font, "Escreva aqui...", (x, y), theme.MUTED
            )
        else:
            theme.draw_spaced_text(
                surface,
                self.font,
                display_text,
                (x, y),
                theme.WHITE if enabled else theme.MUTED,
            )
        if enabled and self.cursor_time < 0.5:
            cursor_x = x + theme.measure_text(self.font, display_text) + 2
            pygame.draw.rect(
                surface,
                theme.WHITE,
                (cursor_x, self.rect.y + 7, 2, self.rect.height - 14),
            )
        surface.set_clip(previous_clip)
