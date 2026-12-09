"""Compõe a tela usando layout, painéis, fontes e o menu reutilizável."""
import pygame

from battle.controller import BattleState
from ui import theme
from ui.layout import BattleLayout
from ui.menu import ActionMenu
from ui.text_box import TextBox
from ui.text_input import TextInput


class BattleScreen:
    def __init__(self, controller):
        self.controller = controller
        self.layout = BattleLayout()
        self.fonts = theme.FontBook()
        self.menu = ActionMenu(self.layout.button_rects)
        self.menu_dialogue = TextBox(self.layout.dialogue_panel.content_rect,
                                     self.fonts.get(20), self.fonts.get(11))
        self.act_dialogue = TextBox(self.layout.act_dialogue_rect,
                                    self.fonts.get(20), self.fonts.get(11))
        self.text_input = TextInput(self.layout.act_input_rect, self.fonts.get(18))
        self.waiting_time = 0
        self._show_dialogue()

    @property
    def act_open(self):
        return self.controller.action == "ACT"

    @property
    def dialogue(self):
        return self.act_dialogue if self.act_open else self.menu_dialogue

    def _show_dialogue(self):
        self.dialogue.set_text("\n".join(self.controller.dialogue_lines),
                               animate=self.controller.state in (
                                   BattleState.ACTION_PREVIEW, BattleState.ACT_RESPONSE))
        if self.controller.state == BattleState.ACT_INPUT:
            pygame.key.start_text_input()
            pygame.key.set_repeat(400, 35)
        else:
            pygame.key.stop_text_input()
            pygame.key.set_repeat()

    def _return_to_menu(self):
        self.controller.return_to_menu()
        self._show_dialogue()

    def _advance_reading(self):
        if self.dialogue.advance():
            if self.controller.state == BattleState.ACT_RESPONSE:
                if not self.controller.act_error:
                    self.text_input.clear()
                self.controller.finish_act_reading()
                self._show_dialogue()
            else:
                self._return_to_menu()

    def handle_event(self, event, mouse_position=None):
        if (event.type == pygame.KEYDOWN and getattr(event, "repeat", False)
                and event.key in (pygame.K_RETURN, pygame.K_SPACE)):
            return
        back_key = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
        back_click = (event.type == pygame.MOUSEBUTTONDOWN and event.button == 3
                      and mouse_position is not None)
        if back_key or back_click:
            self._return_to_menu()
        elif self.controller.state == BattleState.ACT_INPUT:
            message = self.text_input.handle_event(event)
            if message and self.controller.send_act(message):
                self._show_dialogue()
        elif self.controller.state == BattleState.ACT_WAITING:
            return  # A janela continua recebendo eventos, mas não envia duas mensagens.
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
                    self._advance_reading()
            elif (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                  and mouse_position is not None
                  and self.dialogue.rect.collidepoint(mouse_position)):
                if self.dialogue.page_index > 0 and self.dialogue.previous_rect.collidepoint(mouse_position):
                    self.dialogue.previous_page()
                else:
                    self._advance_reading()

    def update(self, dt):
        if self.controller.update():
            self._show_dialogue()
        self.dialogue.update(dt)
        self.text_input.update(dt)
        self.waiting_time += dt

    def _text(self, surface, text, position, size=22, color=theme.WHITE):
        surface.blit(self.fonts.get(size).render(text, False, color), position)

    def _draw_enemy_placeholder(self, surface):
        # Apenas marca a região do futuro sprite; não é a arte final do inimigo.
        area = self.layout.enemy_rect
        frame = pygame.Rect(0, 0, 128, 132)
        frame.center = (area.centerx, area.centery - 4)
        if self.act_open:
            frame.size = (112, 112)
            frame.center = (area.centerx, 104)
        pygame.draw.rect(surface, theme.DARK, frame, 1)
        for text, y, size, color in (
            ("SPRITE", frame.centery - 10, 18, theme.MUTED),
            (self.controller.enemy_name, frame.bottom + 12, 18, theme.WHITE),
        ):
            label = self.fonts.get(size).render(text, False, color)
            surface.blit(label, label.get_rect(midtop=(area.centerx, y)))
        if self.act_open:
            progress = f"CONVENCIMENTO: {self.controller.act_score}%"
            if self.controller.act_convinced:
                progress += " - ACEITOU PARAR"
            self._text(surface, progress, (48, 190), size=11, color=theme.YELLOW)

    def _draw_dialogue(self, surface):
        panel = self.layout.act_panel if self.act_open else self.layout.dialogue_panel
        panel.draw(surface)
        footer_hint = None
        if self.controller.state == BattleState.ACT_INPUT:
            footer_hint = f"ENTER: ENVIAR | {len(self.text_input.text)}/{self.text_input.max_length} CARACTERES"
        elif self.controller.state == BattleState.ACT_WAITING:
            footer_hint = "AGUARDANDO" + "." * (int(self.waiting_time * 2) % 4)
        elif self.controller.state == BattleState.ACT_RESPONSE and self.dialogue.page_complete and not self.dialogue.has_next_page:
            footer_hint = "ENTER: DIGITAR | ESC / DIREITO: VOLTAR"
        self.dialogue.draw(surface, menu_active=self.controller.state == BattleState.PLAYER_MENU,
                           footer_hint=footer_hint)
        if self.act_open:
            self.text_input.draw(surface, enabled=self.controller.state == BattleState.ACT_INPUT)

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
