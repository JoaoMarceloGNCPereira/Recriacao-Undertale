"""Loop do jogo: recebe eventos, desenha e mantém a janela responsiva."""
import pygame

from battle.controller import BattleController, BattleState
from ui.battle_screen import BattleScreen
from ui.layout import DEFAULT_WINDOW_SIZE
from ui.viewport import Viewport
from debug_inspector import DebugInspector
from music_player import MusicPlayer
from ui.start_screen import StartScreen, WINDOW_SIZES
from battle.enemies import ENEMIES


class GameApp:
    def __init__(self, window_size=DEFAULT_WINDOW_SIZE, act_chat=None, start_scene="title", enemy_key="frog"):
        self.window = pygame.display.set_mode(window_size, pygame.RESIZABLE)
        pygame.display.set_caption("Undertale - Battle Prototype")
        self.viewport = Viewport(self.window.get_size())
        self.controller = BattleController(act_chat=act_chat, enemy_key=enemy_key)
        self.screen = BattleScreen(self.controller)
        self.running = True
        self.inspector = DebugInspector()
        self.mouse_position = pygame.mouse.get_pos()
        self.music = MusicPlayer()
        self.sounds = self.screen.sounds
        self.front_menu = StartScreen(self.screen.fonts)
        self.scene = start_scene
        desktop = pygame.display.get_desktop_sizes()[0]
        self.window_sizes = [size for size in WINDOW_SIZES if size[0] <= desktop[0] and size[1] <= desktop[1] - 64]
        if not self.window_sizes:
            self.window_sizes = [(640, 480)]
        if start_scene != "battle":
            self.front_menu.show(start_scene)
        self._sync_music()

    def _sync_music(self):
        theme = self.controller.enemy_theme if self.scene == "battle" else "menu"
        self.music.play(theme)

    def show_scene(self, scene):
        self.screen.set_input_focus(allowed=False)
        self.scene = scene
        self.front_menu.show(scene)
        self._sync_music()

    def start_battle(self, enemy_key):
        # Um encontro novo tem seu próprio estado, mochila e conversa.
        self.controller = BattleController(enemy_key=enemy_key)
        self.screen = BattleScreen(self.controller, sounds=self.sounds)
        self.scene = "battle"
        self._sync_music()

    def _handle_front_menu(self, event, position):
        action = self.front_menu.handle_event(event, position)
        if action is None:
            return
        index, direction = action
        self.front_menu.buttons[index].flash()
        if self.scene == "title":
            self.show_scene("enemies" if index == 0 else "settings")
        elif self.scene == "enemies":
            if index == 3:
                self.show_scene("title")
            else:
                self.start_battle(list(ENEMIES)[index])
        elif index == 0:
            self.music.set_volume(round(self.music.volume + direction * 0.05, 2))
        elif index == 1:
            self.sounds.set_volume(round(self.sounds.volume + direction * 0.05, 2))
        elif index == 2:
            current = self.window.get_size()
            size_index = self.window_sizes.index(current) if current in self.window_sizes else -1
            size = self.window_sizes[(size_index + direction) % len(self.window_sizes)]
            self.window = pygame.display.set_mode(size, pygame.RESIZABLE)
            self.viewport.resize(size)
        else:
            self.show_scene("title")
        self.sounds.play("confirm")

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
                self.screen.set_input_focus(allowed=not self.inspector.enabled and self.scene == "battle")
            return
        if self.inspector.enabled:
            return  # Inspecionar não seleciona, envia, consome nem equipa nada.
        position = self.viewport.to_logical(event.pos) if hasattr(event, "pos") else None
        back = (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE) or (
            event.type == pygame.MOUSEBUTTONDOWN and event.button == 3 and position is not None)
        if self.scene != "battle":
            if back:
                self.show_scene("title")
            else:
                self._handle_front_menu(event, position)
            return
        if back and self.controller.state in (BattleState.PLAYER_MENU, BattleState.VICTORY):
            self.show_scene("enemies")
            return
        self.screen.handle_event(event, position)
        self._sync_music()

    def draw(self):
        self.viewport.resize(self.window.get_size())
        if self.scene == "battle":
            self.screen.draw(self.viewport.canvas)
        else:
            self.front_menu.draw(self.viewport.canvas, self.music.volume, self.sounds.volume, self.window.get_size())
        if self.inspector.enabled:
            self.inspector.collect(self.screen if self.scene == "battle" else self.front_menu)
            position = self.viewport.to_logical(self.mouse_position)
            self.inspector.draw(self.viewport.canvas, position, self.screen.fonts)
        self.viewport.present(self.window)

    def update(self, dt):
        if self.scene == "battle":
            self.screen.update(dt)
        else:
            self.front_menu.update(dt)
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
