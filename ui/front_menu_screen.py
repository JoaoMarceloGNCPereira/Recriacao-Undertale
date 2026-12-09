"""Menus simples antes da batalha: início, configurações e escolha do inimigo."""

import pygame

from battle.enemies import ENEMIES
from ui import theme
from ui.button import Button
from ui.menu_commands import MenuAction, MenuCommand
from config import GAME_TITLE, Scene


class FrontMenuScreen:
    """Desenha as três telas iniciais e devolve comandos com nomes explícitos."""

    def __init__(self, fonts):
        self.fonts = fonts
        self.show(Scene.TITLE)

    def show(self, page):
        """Monta botões e comandos na mesma ordem e reinicia apenas a seleção visual."""
        self.page = Scene(page)
        self.selected_index = 0
        if page == Scene.TITLE:
            labels = ["JOGAR", "CONFIGURACOES"]
            self.commands = [
                MenuCommand(MenuAction.START_GAME),
                MenuCommand(MenuAction.OPEN_SETTINGS),
            ]
            rects = [(136, 220 + i * 72, 368, 48) for i in range(2)]
        elif page == Scene.ENEMY_SELECTION:
            labels = [profile["label"] for profile in ENEMIES.values()] + ["VOLTAR"]
            self.commands = [
                MenuCommand(MenuAction.SELECT_ENEMY, enemy_key=key) for key in ENEMIES
            ]
            self.commands.append(MenuCommand(MenuAction.RETURN_TO_TITLE))
            rects = [(128, 168 + i * 62, 384, 46) for i in range(3)] + [
                (224, 390, 192, 38)
            ]
        else:
            labels = ["MUSICA", "BOTOES", "JANELA", "VOLTAR"]
            self.commands = [
                MenuCommand(MenuAction.ADJUST_MUSIC_VOLUME),
                MenuCommand(MenuAction.ADJUST_EFFECTS_VOLUME),
                MenuCommand(MenuAction.CHANGE_WINDOW_SIZE),
                MenuCommand(MenuAction.RETURN_TO_TITLE),
            ]
            rects = [(90, 164 + i * 56, 460, 44) for i in range(4)]
        self.buttons = [Button(label, rect) for label, rect in zip(labels, rects)]
        self.minus_rects = [pygame.Rect(52, 174 + i * 56, 26, 26) for i in range(3)]
        self.plus_rects = [pygame.Rect(562, 174 + i * 56, 26, 26) for i in range(3)]

    def selected_command(self, adjustment=1):
        """Converte o índice visual em uma ação sem expor números ao controlador."""
        command = self.commands[self.selected_index]
        return MenuCommand(command.action, adjustment, command.enemy_key)

    def handle_event(self, event, position):
        """Retorna um MenuCommand apenas ao confirmar; navegar retorna None."""
        if event.type == pygame.KEYDOWN:
            if getattr(event, "repeat", False):
                return None
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected_index = (self.selected_index - 1) % len(self.buttons)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_index = (self.selected_index + 1) % len(self.buttons)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
                return self.selected_command()
            elif event.key == pygame.K_LEFT and self.page == Scene.SETTINGS:
                return self.selected_command(adjustment=-1)
        elif position is not None:
            for index, button in enumerate(self.buttons):
                if button.contains(position):
                    self.selected_index = index
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        return self.selected_command()
            if (
                self.page == Scene.SETTINGS
                and event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
            ):
                for index in range(3):
                    for rect, direction in (
                        (self.minus_rects[index], -1),
                        (self.plus_rects[index], 1),
                    ):
                        if rect.collidepoint(position):
                            self.selected_index = index
                            return self.selected_command(adjustment=direction)
        return None

    def update(self, dt):
        """Avança timers e movimento usando dt em segundos, sem bloquear os eventos."""
        for button in self.buttons:
            button.update(dt)

    def _center_text(self, surface, text, y, size, color=theme.WHITE):
        """Centraliza um rótulo sem alterar a geometria dos botões."""
        label = self.fonts.get_font(size).render(text, False, color)
        surface.blit(label, label.get_rect(midtop=(320, y)))

    def draw(self, surface, music_volume, effects_volume, window_size):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        surface.fill(theme.BLACK)
        title = {
            Scene.TITLE: GAME_TITLE,
            Scene.ENEMY_SELECTION: "ESCOLHA SEU INIMIGO",
            Scene.SETTINGS: "CONFIGURACOES",
        }[self.page]
        self._center_text(surface, title, 60, 30)
        if self.page == Scene.TITLE:
            self._center_text(surface, "Prototipo de batalhas", 116, 16, theme.MUTED)
        if self.page == Scene.SETTINGS:
            labels = [
                f"MUSICA: {round(music_volume * 100)}%",
                f"BOTOES: {round(effects_volume * 100)}%",
                f"JANELA: {window_size[0]} x {window_size[1]}",
                "VOLTAR",
            ]
            for button, label in zip(self.buttons, labels):
                button.label = label
            for rect, sign in [(rect, "-") for rect in self.minus_rects] + [
                (rect, "+") for rect in self.plus_rects
            ]:
                pygame.draw.rect(surface, theme.ORANGE, rect, 1)
                label = self.fonts.get_font(18).render(sign, False, theme.ORANGE)
                surface.blit(label, label.get_rect(center=rect.center))
        for index, button in enumerate(self.buttons):
            button.draw(surface, self.fonts, selected=index == self.selected_index)
        hint = (
            "ESQ/DIR OU +/-: AJUSTAR | ESC: VOLTAR"
            if self.page == Scene.SETTINGS
            else "CIMA/BAIXO: SELECIONAR | ENTER: CONFIRMAR"
        )
        self._center_text(surface, hint, 452, 11, theme.MUTED)

    def debug_regions(self):
        """Expõe nomes, retângulos e dados simples para a inspeção F3."""
        regions = []
        for index, button in enumerate(self.buttons):
            regions.append(
                (
                    "Menu / " + button.label,
                    button.rect,
                    {
                        "page": self.page,
                        "selected": index == self.selected_index,
                        "text": button.label,
                    },
                )
            )
        if self.page == Scene.SETTINGS:
            for index in range(3):
                regions += [
                    ("Decrease", self.minus_rects[index], {"setting": index}),
                    ("Increase", self.plus_rects[index], {"setting": index}),
                ]
        return regions
