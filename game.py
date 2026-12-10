"""Loop do jogo: recebe eventos, desenha e mantém a janela responsiva."""

import pygame

from battle.controller import BattleController
from battle.state import BattleState
from ui.battle_screen import BattleScreen
from ui.layout import DEFAULT_WINDOW_SIZE
from ui.viewport import Viewport
from debug.inspector import DebugInspector
from debug.attack_launcher import AttackLauncher
from audio.music import MusicPlayer
from ui.front_menu_screen import FrontMenuScreen
from ui.menu_commands import MenuAction
from config import (
    GAME_TITLE,
    Scene,
    WINDOW_SIZES,
    VOLUME_STEP,
    TARGET_FPS,
    WINDOW_BOTTOM_MARGIN,
)


class GameApp:
    """Coordena cenas, janela e eventos; as regras da partida ficam no controlador."""

    def __init__(
        self,
        window_size=DEFAULT_WINDOW_SIZE,
        act_conversation=None,
        start_scene=Scene.TITLE,
        enemy_key="frog",
    ):
        self.window = pygame.display.set_mode(window_size, pygame.RESIZABLE)
        pygame.display.set_caption(GAME_TITLE)
        self.viewport = Viewport(self.window.get_size())
        self.controller = BattleController(
            act_conversation=act_conversation, enemy_key=enemy_key
        )
        self.battle_screen = BattleScreen(self.controller)
        self.running = True
        self.inspector = DebugInspector()
        self.attack_launcher = AttackLauncher()
        self.mouse_position = pygame.mouse.get_pos()
        self.window_focused = True
        self.music = MusicPlayer()
        self.sounds = self.battle_screen.sounds
        self.front_menu = FrontMenuScreen(self.battle_screen.fonts)
        self.scene = Scene(start_scene)
        desktop = pygame.display.get_desktop_sizes()[0]
        self.window_sizes = [
            size
            for size in WINDOW_SIZES
            if size[0] <= desktop[0] and size[1] <= desktop[1] - WINDOW_BOTTOM_MARGIN
        ]
        if not self.window_sizes:
            self.window_sizes = [(640, 480)]
        if start_scene != Scene.BATTLE:
            self.front_menu.show(start_scene)
        self._update_background_music()

    def _update_background_music(self):
        """Só troca de faixa ao mudar de cena ou inimigo, nunca ao trocar de ação."""
        theme = self.controller.enemy_theme if self.scene == Scene.BATTLE else "menu"
        self.music.play(theme)

    def show_scene(self, scene):
        """Abre uma tela inicial e desativa a digitação da batalha anterior."""
        self.battle_screen.set_input_focus(allowed=False)
        self.battle_screen.release_controls()
        pygame.mouse.set_visible(True)
        self.scene = Scene(scene)
        self.front_menu.show(scene)
        self._update_background_music()

    def start_battle(self, enemy_key):
        """Cria um encontro independente, reaproveitando áudio e configurações."""
        # Um encontro novo tem seu próprio estado, mochila e conversa.
        self.controller = BattleController(enemy_key=enemy_key)
        self.battle_screen = BattleScreen(self.controller, sounds=self.sounds)
        self.scene = Scene.BATTLE
        self._update_background_music()

    def _handle_front_menu(self, event, position):
        """Recebe uma ação com nome, em vez de interpretar índices de botões."""
        command = self.front_menu.handle_event(event, position)
        if command is None:
            return
        self.front_menu.buttons[self.front_menu.selected_index].flash()
        self._execute_menu_command(command)
        self.sounds.play("confirm")

    def _execute_menu_command(self, command):
        """Cada opção possui uma ação própria, independente da ordem na interface."""
        if command.action == MenuAction.START_GAME:
            self.show_scene(Scene.ENEMY_SELECTION)
        elif command.action == MenuAction.OPEN_SETTINGS:
            self.show_scene(Scene.SETTINGS)
        elif command.action == MenuAction.RETURN_TO_TITLE:
            self.show_scene(Scene.TITLE)
        elif command.action == MenuAction.SELECT_ENEMY:
            self.start_battle(command.enemy_key)
        elif command.action == MenuAction.ADJUST_MUSIC_VOLUME:
            self._change_music_volume(command.adjustment)
        elif command.action == MenuAction.ADJUST_EFFECTS_VOLUME:
            self._change_effects_volume(command.adjustment)
        elif command.action == MenuAction.CHANGE_WINDOW_SIZE:
            self._change_window_size(command.adjustment)

    def _change_music_volume(self, adjustment):
        """Ajusta o volume em passos de VOLUME_STEP; MusicPlayer limita entre 0 e 1."""
        volume = round(self.music.volume + adjustment * VOLUME_STEP, 2)
        self.music.set_volume(volume)

    def _change_effects_volume(self, adjustment):
        """Aplica o mesmo passo aos efeitos, sem alterar a música de fundo."""
        volume = round(self.sounds.volume + adjustment * VOLUME_STEP, 2)
        self.sounds.set_volume(volume)

    def _change_window_size(self, adjustment):
        """Percorre os tamanhos que cabem no monitor e atualiza a escala do mouse."""
        current_size = self.window.get_size()
        current_index = -1
        if current_size in self.window_sizes:
            current_index = self.window_sizes.index(current_size)
        next_index = (current_index + adjustment) % len(self.window_sizes)
        next_size = self.window_sizes[next_index]
        self.window = pygame.display.set_mode(next_size, pygame.RESIZABLE)
        self.viewport.resize(next_size)

    def process_event(self, event):
        """Encaminha eventos; F3 e perda de foco pausam os minijogos."""
        if event.type == pygame.QUIT:
            self.close()
            return
        if event.type in (pygame.WINDOWFOCUSLOST, pygame.WINDOWFOCUSGAINED):
            self._handle_window_focus(event)
            return
        # Consulta o tamanho atual: o Pygame atualiza a janela ao redimensionar.
        self.viewport.resize(self.window.get_size())
        if hasattr(event, "pos"):
            self.mouse_position = event.pos
        if event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
            self._toggle_inspector(event)
            return
        if (
            self.inspector.enabled
            and self.window_focused
            and self.scene == Scene.BATTLE
        ):
            self._handle_debug_selection(event)
            return
        if self.inspector.enabled or not self.window_focused:
            return  # Inspecionar não seleciona, envia, consome nem equipa nada.
        position = self.viewport.to_logical(self.mouse_position)
        back = (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE) or (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 3
            and position is not None
        )
        if self.scene != Scene.BATTLE:
            if back:
                self.show_scene(Scene.TITLE)
            else:
                self._handle_front_menu(event, position)
            return
        if back and self.controller.state in (
            BattleState.PLAYER_MENU,
            BattleState.VICTORY,
            BattleState.DEFEAT,
        ):
            self.show_scene(Scene.ENEMY_SELECTION)
            return
        self.battle_screen.handle_event(event, position)
        self._update_background_music()

    def close(self):
        """Encerra o loop e a música; o ponto de entrada finaliza o Pygame."""
        self.running = False
        self.music.stop()
        pygame.mouse.set_visible(True)

    def _handle_window_focus(self, event):
        """Suspende entrada ao perder foco e libera teclas que poderiam ficar presas."""
        self.window_focused = event.type == pygame.WINDOWFOCUSGAINED
        self.battle_screen.release_controls()
        self.battle_screen.set_input_focus(
            allowed=self.window_focused
            and not self.inspector.enabled
            and self.scene == Scene.BATTLE
        )

    def _toggle_inspector(self, event):
        """Alterna F3 uma vez por pressão e desativa a digitação enquanto inspeciona."""
        if not getattr(event, "repeat", False):
            self.inspector.enabled = not self.inspector.enabled
            self.battle_screen.release_controls()
            self.battle_screen.set_input_focus(
                allowed=not self.inspector.enabled and self.scene == Scene.BATTLE
            )

    def _handle_debug_selection(self, event):
        """Somente os botões laterais podem iniciar testes enquanto F3 está aberto."""
        selection = self.attack_launcher.handle_event(
            event, self.viewport.to_logical(self.mouse_position)
        )
        if selection is not None:
            self._launch_debug_attack(*selection)

    def _launch_debug_attack(self, enemy_key, pattern_class):
        """Atalho explícito de teste: restaura HP, reinicia a defesa e sai do F3."""
        if (
            self.controller.enemy_theme != enemy_key
            or self.controller.state
            in (
                BattleState.DEFEAT,
                BattleState.VICTORY,
            )
            or self.controller.enemy.current_hp <= 0
        ):
            self.start_battle(enemy_key)
        self.battle_screen.release_controls()
        self.battle_screen.attack_view.clear()
        self.controller.player.current_hp = self.controller.player.max_hp
        self.controller.start_defense()
        self.battle_screen.defense_view.start(self.controller, pattern_class)
        self.inspector.enabled = False
        self.battle_screen._refresh_dialogue()
        self._update_background_music()

    def draw(self):
        """Desenha a cena e sua inspeção na tela lógica, depois apresenta na janela."""
        self.viewport.resize(self.window.get_size())
        if self.scene == Scene.BATTLE:
            self.battle_screen.draw(self.viewport.canvas)
        else:
            self.front_menu.draw(
                self.viewport.canvas,
                self.music.volume,
                self.sounds.volume,
                self.window.get_size(),
            )
        if self.inspector.enabled:
            self.inspector.collect(
                self.battle_screen if self.scene == Scene.BATTLE else self.front_menu
            )
            position = self.viewport.to_logical(self.mouse_position)
            self.inspector.draw(
                self.viewport.canvas, position, self.battle_screen.fonts
            )
            if self.scene == Scene.BATTLE:
                self.attack_launcher.draw(
                    self.viewport.canvas, self.battle_screen.fonts
                )
        self.viewport.present(self.window)

    def update(self, dt):
        """Avança a cena usando segundos; F3 e perda de foco preservam os timers."""
        if self.inspector.enabled or not self.window_focused:
            return
        if self.scene == Scene.BATTLE:
            self.battle_screen.update(dt)
        else:
            self.front_menu.update(dt)
        self._update_background_music()

    def run(self):
        """Executa eventos → atualização → desenho até close() encerrar o loop."""
        clock = pygame.time.Clock()
        while self.running:
            dt = clock.tick(TARGET_FPS) / 1000
            for event in pygame.event.get():
                self.process_event(event)
            if self.running:
                self.update(dt)
                self.draw()
