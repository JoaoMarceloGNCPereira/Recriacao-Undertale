"""Compõe a tela usando layout, painéis, fontes e o menu reutilizável."""
import pygame

from battle.controller import BattleState
from ui import theme
from ui.layout import BattleLayout
from ui.menu import ActionMenu


class BattleScreen:
    def __init__(self, controller):
        self.controller = controller
        self.layout = BattleLayout()
        self.fonts = theme.FontBook()
        self.menu = ActionMenu(self.layout.button_rects)

    def handle_event(self, event, mouse_position=None):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.controller.return_to_menu()
        elif self.controller.state == BattleState.PLAYER_MENU:
            action = self.menu.handle_event(event, mouse_position)
            if action:
                self.controller.select_action(action)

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
        # O painel corta qualquer conteúdo externo à sua área interna.
        previous_clip = surface.get_clip()
        surface.set_clip(panel.content_rect)
        for index, line in enumerate(self.controller.dialogue_lines):
            self._text(surface, line, (panel.content_rect.x, panel.content_rect.y + index * 28))
        surface.set_clip(previous_clip)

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
        self._text(surface, "SETAS / A-D: SELECIONAR   ENTER: CONFIRMAR   ESC: VOLTAR",
                   (32, 7), size=12, color=theme.MUTED)
        self._draw_enemy_placeholder(surface)
        self._draw_dialogue(surface)
        self._draw_status(surface)
        self.layout.menu_panel.draw(surface)
        self.menu.draw(surface, self.fonts)
