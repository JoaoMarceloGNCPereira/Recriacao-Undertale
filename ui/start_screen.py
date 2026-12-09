"""Menus simples antes da batalha: início, configurações e escolha do inimigo."""
import pygame

from battle.enemies import ENEMIES
from ui import theme
from ui.button import Button

GAME_TITLE = "TITULO PROVISORIO"
WINDOW_SIZES = [(640, 480), (960, 720), (1280, 720), (1280, 960)]


class StartScreen:
    def __init__(self, fonts):
        self.fonts = fonts
        self.show("title")

    def show(self, page):
        self.page = page
        self.selected_index = 0
        if page == "title":
            labels = ["JOGAR", "CONFIGURACOES"]
            rects = [(136, 220 + i * 72, 368, 48) for i in range(2)]
        elif page == "enemies":
            labels = [profile["label"] for profile in ENEMIES.values()] + ["VOLTAR"]
            rects = [(128, 168 + i * 62, 384, 46) for i in range(3)] + [(224, 390, 192, 38)]
        else:
            labels = ["MUSICA", "BOTOES", "JANELA", "VOLTAR"]
            rects = [(90, 164 + i * 56, 460, 44) for i in range(4)]
        self.buttons = [Button(label, rect) for label, rect in zip(labels, rects)]
        self.minus_rects = [pygame.Rect(52, 174 + i * 56, 26, 26) for i in range(3)]
        self.plus_rects = [pygame.Rect(562, 174 + i * 56, 26, 26) for i in range(3)]

    def handle_event(self, event, position):
        if event.type == pygame.KEYDOWN:
            if getattr(event, "repeat", False):
                return None
            if event.key in (pygame.K_UP, pygame.K_w):
                self.selected_index = (self.selected_index - 1) % len(self.buttons)
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                self.selected_index = (self.selected_index + 1) % len(self.buttons)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_RIGHT):
                return self.selected_index, 1
            elif event.key == pygame.K_LEFT and self.page == "settings":
                return self.selected_index, -1
        elif position is not None:
            for index, button in enumerate(self.buttons):
                if button.contains(position):
                    self.selected_index = index
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        return index, 1
            if self.page == "settings" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for index in range(3):
                    for rect, direction in ((self.minus_rects[index], -1), (self.plus_rects[index], 1)):
                        if rect.collidepoint(position):
                            self.selected_index = index
                            return index, direction
        return None

    def update(self, dt):
        for button in self.buttons:
            button.update(dt)

    def _center_text(self, surface, text, y, size, color=theme.WHITE):
        label = self.fonts.get(size).render(text, False, color)
        surface.blit(label, label.get_rect(midtop=(320, y)))

    def draw(self, surface, music_volume, effects_volume, window_size):
        surface.fill(theme.BLACK)
        title = {"title": GAME_TITLE, "enemies": "ESCOLHA SEU INIMIGO", "settings": "CONFIGURACOES"}[self.page]
        self._center_text(surface, title, 60, 30)
        if self.page == "title":
            self._center_text(surface, "Prototipo de batalhas", 116, 16, theme.MUTED)
        if self.page == "settings":
            labels = [f"MUSICA: {round(music_volume * 100)}%", f"BOTOES: {round(effects_volume * 100)}%",
                      f"JANELA: {window_size[0]} x {window_size[1]}", "VOLTAR"]
            for button, label in zip(self.buttons, labels):
                button.label = label
            for rect, sign in [(rect, "-") for rect in self.minus_rects] + [(rect, "+") for rect in self.plus_rects]:
                pygame.draw.rect(surface, theme.ORANGE, rect, 1)
                label = self.fonts.get(18).render(sign, False, theme.ORANGE)
                surface.blit(label, label.get_rect(center=rect.center))
        for index, button in enumerate(self.buttons):
            button.draw(surface, self.fonts, selected=index == self.selected_index)
        hint = "ESQ/DIR OU +/-: AJUSTAR | ESC: VOLTAR" if self.page == "settings" else "CIMA/BAIXO: SELECIONAR | ENTER: CONFIRMAR"
        self._center_text(surface, hint, 452, 11, theme.MUTED)

    def debug_regions(self):
        regions = []
        for index, button in enumerate(self.buttons):
            regions.append(("Menu / " + button.label, button.rect,
                            {"page": self.page, "selected": index == self.selected_index, "text": button.label}))
        if self.page == "settings":
            for index in range(3):
                regions += [("Decrease", self.minus_rects[index], {"setting": index}),
                            ("Increase", self.plus_rects[index], {"setting": index})]
        return regions
