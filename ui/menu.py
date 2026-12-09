"""Seleção por eventos: mouse e teclado compartilham o mesmo índice."""

import pygame

from ui.button import Button


class ActionMenu:
    """Guarda a seleção visual das quatro ações, sem conhecer suas regras."""

    def __init__(self, rects):
        self.buttons = [
            Button(label, rect)
            for label, rect in zip(("FIGHT", "ACT", "ITEM", "MERCY"), rects)
        ]
        self.selected_index = 0

    @property
    def selected_action(self):
        """Rótulo da opção selecionada que será enviado ao controlador."""
        return self.buttons[self.selected_index].label

    def button_for_action(self, action):
        """Busca pela ação, sem depender de MERCY ocupar a quarta posição."""
        for button in self.buttons:
            if button.label == action:
                return button
        raise ValueError(f"Acao de menu desconhecida: {action}")

    def handle_event(self, event, mouse_position=None):
        """Recebe um evento sem bloquear e devolve uma escolha quando confirmada."""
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
        """Avança timers e movimento usando dt em segundos, sem bloquear os eventos."""
        for button in self.buttons:
            button.update(dt)

    def draw(self, surface, fonts, mercy_available=False):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        for index, button in enumerate(self.buttons):
            button.draw(
                surface,
                fonts,
                selected=index == self.selected_index,
                available=mercy_available and button.label == "MERCY",
            )
