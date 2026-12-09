"""Loop do jogo: recebe eventos, desenha e mantém a janela responsiva."""
import pygame

from battle.controller import BattleController, BattleState
from ui.battle_screen import BattleScreen
from ui.layout import DEFAULT_WINDOW_SIZE
from ui.viewport import Viewport
from debug_inspector import DebugInspector
from music_player import MusicPlayer


class GameApp:
    def __init__(self, window_size=DEFAULT_WINDOW_SIZE, act_chat=None):
        self.window = pygame.display.set_mode(window_size, pygame.RESIZABLE)
        pygame.display.set_caption("Undertale - Battle Prototype")
        self.viewport = Viewport(self.window.get_size())
        self.controller = BattleController(act_chat=act_chat)
        self.screen = BattleScreen(self.controller)
        self.running = True
        self.inspector = DebugInspector()
        self.mouse_position = pygame.mouse.get_pos()
        self.music = MusicPlayer()
        self._sync_music()

    def _sync_music(self):
        theme = "menu" if self.controller.state in (BattleState.PLAYER_MENU, BattleState.VICTORY) else self.controller.enemy_theme
        self.music.play(theme)

    def process_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            self.music.stop()
            return
        # Consulta o tamanho atual: o Pygame atualiza a janela ao redimensionar.
        self.viewport.resize(self.window.get_size())
        if hasattr(event, "pos"):
            self.mouse_position = event.pos
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
            if not getattr(event, "repeat", False):
                self.inspector.enabled = not self.inspector.enabled
                self.screen.set_input_focus(allowed=not self.inspector.enabled)
            return
        if self.inspector.enabled:
            return  # Inspecionar não seleciona, envia, consome nem equipa nada.
        position = self.viewport.to_logical(event.pos) if hasattr(event, "pos") else None
        self.screen.handle_event(event, position)
        self._sync_music()

    def draw(self):
        self.viewport.resize(self.window.get_size())
        self.screen.draw(self.viewport.canvas)
        if self.inspector.enabled:
            self.inspector.collect(self.screen)
            position = self.viewport.to_logical(self.mouse_position)
            self.inspector.draw(self.viewport.canvas, position, self.screen.fonts)
        self.viewport.present(self.window)

    def update(self, dt):
        self.screen.update(dt)
        self._sync_music()

    def run(self):
        clock = pygame.time.Clock()
        while self.running:
            dt = clock.tick(60) / 1000
            for event in pygame.event.get():
                self.process_event(event)
            if self.running:
                self.update(dt)
                self.draw()
