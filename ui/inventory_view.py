"""Lista paginada da Backpack existente. A tela não aplica efeitos dos itens."""

import pygame

from models.items import Potion, Weapon
from ui import theme
from ui.button import draw_heart


class InventoryView:
    """Apresenta uma página e devolve o índice confirmado, sem consumir objetos."""

    def __init__(self, rect, fonts):
        self.rect = pygame.Rect(rect)
        self.fonts = fonts
        self.rows_per_page = 3
        self.selected_index = 0
        self.notice = ""
        self.flash_item = None
        self.flash_time = 0
        self.flash_success = False
        self.row_rects = [
            pygame.Rect(self.rect.x, self.rect.y + 24 + row * 26, self.rect.width, 26)
            for row in range(self.rows_per_page)
        ]
        self.previous_rect = pygame.Rect(self.rect.left, self.rect.bottom - 14, 12, 12)
        self.next_rect = pygame.Rect(
            self.rect.right - 12, self.rect.bottom - 14, 12, 12
        )

    @property
    def page_index(self):
        """Calcula a página que contém a seleção atual da mochila."""
        return self.selected_index // self.rows_per_page

    def flash(self, item, success):
        """Inicia um destaque temporário; update() controla seu término."""
        self.flash_item = item
        self.flash_success = success
        self.flash_time = 0.18

    def update(self, dt):
        """Avança timers e movimento usando dt em segundos, sem bloquear os eventos."""
        self.flash_time = max(0, self.flash_time - dt)
        if self.flash_time == 0:
            self.flash_item = None

    def keep_selection_in_bounds(self, backpack):
        """Corrige o índice se o último item selecionado tiver sido consumido."""
        self.selected_index = max(0, min(self.selected_index, len(backpack.items) - 1))

    def change_page(self, direction, backpack):
        """Muda a seleção de página sem ultrapassar as entradas da mochila."""
        last_page = max(0, (len(backpack.items) - 1) // self.rows_per_page)
        page = max(0, min(last_page, self.page_index + direction))
        row = self.selected_index % self.rows_per_page
        self.selected_index = min(
            page * self.rows_per_page + row, max(0, len(backpack.items) - 1)
        )

    def handle_event(self, event, backpack, mouse_position=None):
        """Navegação só altera o cursor; Enter/clique retorna um índice ou None."""
        self.keep_selection_in_bounds(backpack)
        if not backpack.items:
            return None
        previous_selection = self.selected_index
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected_index = (self.selected_index - 1) % len(backpack.items)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_index = (self.selected_index + 1) % len(backpack.items)
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                self.change_page(-1, backpack)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.change_page(1, backpack)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.selected_index
        elif mouse_position is not None:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.previous_rect.collidepoint(mouse_position):
                    self.change_page(-1, backpack)
                elif self.next_rect.collidepoint(mouse_position):
                    self.change_page(1, backpack)
                else:
                    for row, rect in enumerate(self.row_rects):
                        index = self.page_index * self.rows_per_page + row
                        if index < len(backpack.items) and rect.collidepoint(
                            mouse_position
                        ):
                            self.selected_index = index
                            return index
            elif event.type == pygame.MOUSEMOTION:
                for row, rect in enumerate(self.row_rects):
                    index = self.page_index * self.rows_per_page + row
                    if index < len(backpack.items) and rect.collidepoint(
                        mouse_position
                    ):
                        self.selected_index = index
                        break
        if self.selected_index != previous_selection:
            self.notice = ""
        return None

    def _fit_text(self, text, font, width):
        """Abrevia a apresentação para caber, preservando o nome original."""
        if theme.measure_text(font, text) <= width:
            return text
        while text and theme.measure_text(font, text + "...") > width:
            text = text[:-1]
        return text + "..."

    def draw(self, surface, backpack):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        self.keep_selection_in_bounds(backpack)
        previous_clip = surface.get_clip()
        surface.set_clip(self.rect.clip(previous_clip))
        font = self.fonts.get_font(18)
        small_font = self.fonts.get_font(12)
        hint_font = self.fonts.get_font(11)
        theme.draw_spaced_text(
            surface, self.fonts.get_font(14), "MOCHILA", self.rect.topleft
        )
        self._draw_item_rows(surface, backpack, font, small_font)
        self._draw_action_message(surface, backpack, small_font)
        self._draw_page_navigation(surface, backpack, hint_font)
        surface.set_clip(previous_clip)

    def _draw_item_rows(self, surface, backpack, font, small_font):
        """Desenha só os objetos desta página, preservando identidade no flash."""
        start = self.page_index * self.rows_per_page
        for row, item in enumerate(backpack.items[start : start + self.rows_per_page]):
            rect = self.row_rects[row]
            selected = start + row == self.selected_index
            color = theme.YELLOW if selected else theme.WHITE
            if selected:
                pygame.draw.rect(surface, theme.DARK, rect)
            if item is self.flash_item and self.flash_time > 0:
                pygame.draw.rect(
                    surface,
                    theme.SUCCESS_FLASH if self.flash_success else theme.ERROR_FLASH,
                    rect,
                )
                color = theme.WHITE
            if selected:
                draw_heart(surface, (rect.x + 2, rect.centery - 5), size=10)
            equipped = "EQ " if backpack.equipped_weapon is item else ""
            info = (
                f"{equipped}x{item.quantity}  DUR {round(item.durability_ratio * 100)}%"
            )
            info_width = theme.measure_text(small_font, info)
            name = self._fit_text(item.name, font, rect.width - info_width - 36)
            theme.draw_spaced_text(surface, font, name, (rect.x + 20, rect.y), color)
            theme.draw_spaced_text(
                surface, small_font, info, (rect.right - info_width, rect.y + 4), color
            )

    def _draw_action_message(self, surface, backpack, small_font):
        """A mensagem da última ação tem prioridade sobre a dica do item selecionado."""
        hint = "Sua mochila esta vazia."
        if backpack.items:
            item = backpack.items[self.selected_index]
            if isinstance(item, Potion):
                hint = f"ENTER: USAR | HP +{item.healing_points} FOR +{item.strength_points} DEF +{item.defense_points}"
            elif isinstance(item, Weapon):
                action = "DESEQUIPAR" if backpack.equipped_weapon is item else "EQUIPAR"
                hint = f"ENTER: {action} | TIPO: {item.weapon_type.upper()}"
            else:
                hint = "SEM USO: " + item.description
        theme.draw_spaced_text(
            surface,
            small_font,
            self._fit_text(self.notice or hint, small_font, self.rect.width),
            (self.rect.x, self.rect.y + 106),
            theme.MUTED,
        )

    def _draw_page_navigation(self, surface, backpack, hint_font):
        """Mostra controles de página apenas quando há entradas nessa direção."""
        footer_y = self.rect.bottom - hint_font.get_linesize()
        theme.draw_spaced_text(
            surface,
            hint_font,
            "CIMA/BAIXO: ITEM  ESQ/DIR: PAGINA",
            (self.rect.x + 20, footer_y),
            theme.MUTED,
        )
        pages = max(
            1, (len(backpack.items) + self.rows_per_page - 1) // self.rows_per_page
        )
        counter = hint_font.render(f"{self.page_index + 1}/{pages}", False, theme.MUTED)
        surface.blit(
            counter, counter.get_rect(topright=(self.rect.right - 22, footer_y))
        )
        if self.page_index > 0:
            r = self.previous_rect
            pygame.draw.polygon(
                surface, theme.YELLOW, [r.midleft, r.topright, r.bottomright]
            )
        if self.page_index + 1 < pages:
            r = self.next_rect
            pygame.draw.polygon(
                surface, theme.YELLOW, [r.topleft, r.midright, r.bottomleft]
            )
