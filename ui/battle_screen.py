"""Compõe a tela usando layout, painéis, fontes e o menu reutilizável."""
import pygame

from battle.controller import BattleState
from ui import theme
from ui.layout import BattleLayout
from ui.menu import ActionMenu
from ui.text_box import TextBox


class BattleScreen:
    def __init__(self, controller):
        self.controller = controller
        self.layout = BattleLayout()
        self.fonts = theme.FontBook()
        self.menu = ActionMenu(self.layout.button_rects)
        self.dialogue = TextBox(self.layout.dialogue_panel.content_rect,
                                self.fonts.get(20), self.fonts.get(11))
        self._show_dialogue()

    def _show_dialogue(self):
        self.dialogue.set_text("\n".join(self.controller.dialogue_lines),
                               animate=self.controller.state != BattleState.PLAYER_MENU)

    def _return_to_menu(self):
        self.controller.return_to_menu()
        self._show_dialogue()

    def handle_event(self, event, mouse_position=None):
        if (event.type == pygame.KEYDOWN and getattr(event, "repeat", False)
                and event.key in (pygame.K_RETURN, pygame.K_SPACE)):
            return
        back_key = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        back_click = (event.type == pygame.MOUSEBUTTONDOWN and event.button == 3
                      and mouse_position is not None)
        if back_key or back_click:
            self._return_to_menu()
        elif self.controller.state == BattleState.PLAYER_MENU:
            action = self.menu.handle_event(event, mouse_position)
            if action:
                self.controller.select_action(action)
                self._show_dialogue()
        else:
            # Um toque corresponde a uma ação, sem pular páginas ao segurar Enter.
            if event.type == pygame.KEYDOWN and not getattr(event, "repeat", False):
                if event.key == pygame.K_LEFT:
                    self.dialogue.previous_page()
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
                    if self.dialogue.advance():
                        self._return_to_menu()
            elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                  and mouse_position is not None
                  and self.layout.dialogue_panel.rect.collidepoint(mouse_position)):
                if self.dialogue.page_index > 0 and self.dialogue.previous_rect.collidepoint(mouse_position):
                    self.dialogue.previous_page()
                elif self.dialogue.advance():
                    self._return_to_menu()

    def update(self, dt):
        self.dialogue.update(dt)

    def _text(self, surface, text, position, size=22, color=theme.WHITE):
        surface.blit(self.fonts.get(size).render(text, False, color), position)

    def _draw_enemy_placeholder(self, surface):
        # Apenas marca a região do futuro sprite; não é a arte final do inimigo.
        area = self.layout.enemy_rect
        frame = pygame.Rect(0, 0, 128, 132)
        frame.center = (area.centerx, area.centery - 4)
        pygame.draw.rect(surface, theme.DARK, frame, 1)
        for text, y, size, color in (
            ("SPRITE", frame.centery - 10, 18, theme.MUTED),
            (self.controller.enemy_name, frame.bottom + 12, 18, theme.WHITE),
        ):
            label = self.fonts.get(size).render(text, False, color)
            surface.blit(label, label.get_rect(midtop=(area.centerx, y)))

    def _draw_dialogue(self, surface):
        panel = self.layout.dialogue_panel
        panel.draw(surface)
        self.dialogue.draw(surface, menu_active=self.controller.state == BattleState.PLAYER_MENU)

    def _draw_status(self, surface):
        data = self.controller
        area = self.layout.status_rect
        self._text(surface, data.player_name, (area.x, area.y), size=20)
        self._text(surface, f"LV {data.level}", (area.x + 122, area.y), size=20)
        self._text(surface, "HP", (area.x + 236, area.y + 2), size=16)
        bar = pygame.Rect(area.x + 270, area.y, 64, 20)
        pygame.draw.rect(surface, theme.RED, bar)
        ratio = max(0, min(1, data.current_hp / max(1, data.max_hp)))
        pygame.draw.rect(surface, theme.YELLOW, (bar.x, bar.y, round(bar.width * ratio), bar.height))
        self._text(surface, f"{data.current_hp} / {data.max_hp}", (bar.right + 14, area.y), size=20)

    def draw(self, surface):
        surface.fill(theme.BLACK)
        self._text(surface, "SETAS: SELECIONAR   ENTER: CONFIRMAR   ESC / MOUSE DIREITO: VOLTAR",
                   (32, 7), size=12, color=theme.MUTED)
        self._draw_enemy_placeholder(surface)
        self._draw_dialogue(surface)
        self._draw_status(surface)
        self.layout.menu_panel.draw(surface)
        self.menu.draw(surface, self.fonts)
