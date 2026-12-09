"""Texto com quebra de linhas, páginas e digitação progressiva, sem bloquear o loop."""

import pygame

from ui import theme


class TextBox:
    """Recebe texto pronto. Medição, páginas e animação não conhecem a API de IA."""

    def __init__(self, rect, font, hint_font, characters_per_second=90):
        self.rect = pygame.Rect(rect)
        self.font = font
        self.hint_font = hint_font
        self.characters_per_second = characters_per_second
        self.line_height = font.get_linesize() + 2
        self.footer_height = hint_font.get_linesize() + 2
        self.lines_per_page = max(
            1, (self.rect.height - self.footer_height) // self.line_height
        )
        self.previous_rect = pygame.Rect(self.rect.left, self.rect.bottom - 14, 12, 12)
        self.next_rect = pygame.Rect(
            self.rect.right - 12, self.rect.bottom - 14, 12, 12
        )
        self.set_text("")

    def _wrap_lines(self, text):
        """Quebra texto pelo espaço disponível, respeitando palavras e novas linhas."""
        lines = []
        for paragraph in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
            line = ""
            for word in paragraph.split():
                candidate = f"{line} {word}" if line else word
                if theme.measure_text(self.font, candidate) <= self.rect.width:
                    line = candidate
                    continue
                if line:
                    lines.append(line)
                # Uma palavra enorme (ou URL) também precisa caber no painel.
                while self.font.size(word)[0] > self.rect.width:
                    length = 1
                    while (
                        length < len(word)
                        and self.font.size(word[: length + 1])[0] <= self.rect.width
                    ):
                        length += 1
                    lines.append(word[:length])
                    word = word[length:]
                line = word
            lines.append(line)
        return lines

    def set_text(self, text, animate=True):
        """Recalcula linhas/páginas e inicia a leitura da primeira página."""
        lines = self._wrap_lines(text)
        self.pages = [
            "\n".join(lines[start : start + self.lines_per_page])
            for start in range(0, len(lines), self.lines_per_page)
        ]
        self.page_index = 0
        self.visible_characters = 0.0 if animate else float(len(self.page_text))

    @property
    def page_text(self):
        """Texto completo da página atual, antes do efeito progressivo."""
        return self.pages[self.page_index]

    @property
    def page_complete(self):
        """Indica se todos os caracteres da página já ficaram visíveis."""
        return self.visible_characters >= len(self.page_text)

    @property
    def has_next_page(self):
        """Indica se existe outra página além da atual."""
        return self.page_index + 1 < len(self.pages)

    def update(self, dt):
        """Revela caracteres pelo tempo decorrido, sem depender da taxa de frames."""
        self.visible_characters = min(
            len(self.page_text),
            self.visible_characters + self.characters_per_second * dt,
        )

    def advance_or_complete_page(self):
        """Primeiro revela, depois avança; True indica que a leitura terminou."""
        if not self.page_complete:
            self.visible_characters = float(len(self.page_text))
        elif self.has_next_page:
            self.page_index += 1
            self.visible_characters = 0.0
        else:
            return True
        return False

    def previous_page(self):
        """Volta uma página e a mostra completa para releitura."""
        if self.page_index > 0:
            self.page_index -= 1
            # Uma página já lida pode aparecer inteira ao voltar.
            self.visible_characters = float(len(self.page_text))

    def draw(self, surface, menu_active=False, footer_hint=None):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        previous_clip = surface.get_clip()
        surface.set_clip(self.rect.clip(previous_clip))
        visible_text = self.page_text[: int(self.visible_characters)]
        for index, line in enumerate(visible_text.split("\n")):
            theme.draw_spaced_text(
                surface,
                self.font,
                line,
                (self.rect.x, self.rect.y + index * self.line_height),
            )

        if menu_active:
            hint = "ENTER: ESCOLHER"
        elif not self.page_complete:
            hint = "ENTER / CLIQUE: COMPLETAR"
        elif self.has_next_page:
            hint = "ENTER / DIREITA: PROXIMA"
        else:
            hint = "ENTER: MENU | ESC / BOTAO DIREITO: VOLTAR"
        if footer_hint is not None:
            hint = footer_hint
        footer_y = self.rect.bottom - self.footer_height
        surface.blit(
            self.hint_font.render(hint, False, theme.MUTED),
            (self.rect.x + 20, footer_y),
        )

        if len(self.pages) > 1:
            counter = self.hint_font.render(
                f"{self.page_index + 1}/{len(self.pages)}", False, theme.MUTED
            )
            surface.blit(
                counter, counter.get_rect(topright=(self.rect.right - 22, footer_y))
            )
        if not menu_active:
            if self.page_index > 0:
                r = self.previous_rect
                pygame.draw.polygon(
                    surface, theme.YELLOW, [r.midleft, r.topright, r.bottomright]
                )
            if self.page_complete and self.has_next_page:
                r = self.next_rect
                pygame.draw.polygon(
                    surface, theme.YELLOW, [r.topleft, r.midright, r.bottomleft]
                )
        surface.set_clip(previous_clip)
