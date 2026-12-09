"""Loop do jogo: recebe eventos, desenha e mantém a janela responsiva."""
import pygame

from battle.controller import BattleController
from ui.battle_screen import BattleScreen
from ui.layout import DEFAULT_WINDOW_SIZE
from ui.viewport import Viewport


class GameApp:
    def __init__(self, window_size=DEFAULT_WINDOW_SIZE, act_chat=None):
        self.window = pygame.display.set_mode(window_size, pygame.RESIZABLE)
        pygame.display.set_caption("Undertale - Battle Prototype")
        self.viewport = Viewport(self.window.get_size())
        self.controller = BattleController(act_chat=act_chat)
        self.screen = BattleScreen(self.controller)
        self.running = True

    def process_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        # Consulta o tamanho atual: o Pygame atualiza a janela ao redimensionar.
        self.viewport.resize(self.window.get_size())
        position = self.viewport.to_logical(event.pos) if hasattr(event, "pos") else None
        self.screen.handle_event(event, position)

    def draw(self):
        self.viewport.resize(self.window.get_size())
        self.screen.draw(self.viewport.canvas)
        self.viewport.present(self.window)

    def update(self, dt):
        self.screen.update(dt)

    def run(self):
        clock = pygame.time.Clock()
        while self.running:
            dt = clock.tick(60) / 1000
            for event in pygame.event.get():
                self.process_event(event)
            if self.running:
                self.update(dt)
                self.draw()
