"""Seleção por eventos: mouse e teclado compartilham o mesmo índice."""
import pygame

from ui.button import Button


class ActionMenu:
    def __init__(self, rects):
        self.buttons = [Button(label, rect) for label, rect in zip(
            ("FIGHT", "ACT", "ITEM", "MERCY"), rects
        )]
        self.selected_index = 0

    @property
    def selected_action(self):
        return self.buttons[self.selected_index].label

    def handle_event(self, event, mouse_position=None):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self.selected_index = (self.selected_index - 1) % len(self.buttons)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.selected_index = (self.selected_index + 1) % len(self.buttons)
            elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                return self.selected_action
        elif event.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            for index, button in enumerate(self.buttons):
                if button.contains(mouse_position):
                    self.selected_index = index
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        return button.label
                    break
        return None

    def update(self, dt):
        for button in self.buttons:
            button.update(dt)

    def draw(self, surface, fonts, mercy_available=False):
        for index, button in enumerate(self.buttons):
            button.draw(surface, fonts, selected=index == self.selected_index,
                        available=mercy_available and button.label == "MERCY")
