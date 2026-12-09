"""Início, opções e encontros novos sem depender da API."""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame

from battle.enemies import ENEMIES
from battle.controller import BattleState
from game import GameApp
from ui.menu_commands import MenuAction, MenuCommand


class FrontMenuTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.app = GameApp()

    def key(self, key):
        self.app.process_event(pygame.event.Event(pygame.KEYDOWN, key=key))

    def test_start_game_goes_to_enemy_selection_then_shared_battle(self):
        self.assertEqual(self.app.scene, "title")
        self.assertEqual(self.app.music.current_theme, "menu")
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.scene, "enemies")
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.scene, "battle")
        self.assertEqual(self.app.controller.enemy_theme, "frog")

    def test_each_enemy_uses_its_existing_factory_and_dynamic_dialogue(self):
        for key, profile in ENEMIES.items():
            self.app.start_battle(key)
            self.assertEqual(self.app.controller.enemy_name, profile["factory"].NAME)
            self.assertIs(
                self.app.controller.act_conversation.enemy_factory, profile["factory"]
            )
            self.assertEqual(self.app.music.current_theme, key)
            self.assertIs(
                self.app.controller.act_conversation.enemy, self.app.controller.enemy
            )
            self.assertIsNone(self.app.controller.enemy._chat_client)  # Sem chave/rede.
            self.app.controller.select_action("ACT")
            self.assertIn(
                profile["factory"].NAME, " ".join(self.app.controller.dialogue_lines)
            )
            self.app.draw()

    def test_music_does_not_restart_between_battle_actions(self):
        self.app.start_battle("knight")
        with patch("pygame.mixer.music.load", wraps=pygame.mixer.music.load) as load:
            for index in (1, 0, 2, 3):
                self.app.battle_screen.menu.selected_index = index
                self.key(pygame.K_RETURN)
                self.app.update(0.1)
                self.assertEqual(self.app.music.current_theme, "knight")
                self.key(pygame.K_ESCAPE)
            load.assert_not_called()

    def test_new_encounter_resets_inventory_chat_and_victory_state(self):
        self.app.start_battle("frog")
        old = self.app.controller
        old.backpack.items.clear()
        old.state = BattleState.VICTORY
        self.key(pygame.K_ESCAPE)
        self.assertEqual(self.app.scene, "enemies")
        self.assertEqual(self.app.music.current_theme, "menu")
        self.app.front_menu.selected_index = 2
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.controller.enemy_theme, "skeleton")
        self.assertEqual(len(self.app.controller.backpack.items), 8)
        self.assertIsNot(self.app.controller.act_conversation, old.act_conversation)
        self.assertFalse(self.app.controller.act_convinced)

    def test_settings_change_volume_clamp_and_keep_values_across_battles(self):
        self.app.show_scene("settings")
        self.key(pygame.K_RIGHT)
        self.assertAlmostEqual(self.app.music.volume, 0.30)
        self.app.front_menu.selected_index = 1
        for _ in range(25):
            self.key(pygame.K_LEFT)
        self.assertEqual(self.app.sounds.volume, 0)
        self.key(pygame.K_RIGHT)
        self.assertAlmostEqual(self.app.sounds.volume, 0.05)
        self.app.start_battle("skeleton")
        self.assertAlmostEqual(self.app.music.volume, 0.30)
        self.assertAlmostEqual(self.app.battle_screen.sounds.volume, 0.05)
        self.assertTrue(
            all(
                sound.get_volume() <= 0.06
                for sound in self.app.battle_screen.sounds.sounds.values()
            )
        )

    def test_mouse_settings_and_resize_work_with_viewport(self):
        self.app.show_scene("settings")
        self.app.window = pygame.display.set_mode((1280, 720), pygame.RESIZABLE)
        self.app.viewport.resize((1280, 720))
        rect = self.app.front_menu.plus_rects[0]
        viewport = self.app.viewport
        position = (
            round(
                viewport.display_rect.x
                + rect.centerx * viewport.display_rect.width / 640
            ),
            round(
                viewport.display_rect.y
                + rect.centery * viewport.display_rect.height / 480
            ),
        )
        self.app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=position, button=1)
        )
        self.assertAlmostEqual(self.app.music.volume, 0.30)
        self.app.front_menu.selected_index = 2
        self.key(pygame.K_RETURN)
        self.assertIn(self.app.window.get_size(), self.app.window_sizes)
        self.app.draw()

    def test_inspector_supports_front_menu_without_activating_buttons(self):
        self.key(pygame.K_F3)
        self.key(pygame.K_RETURN)
        self.app.draw()
        self.assertEqual(self.app.scene, "title")
        self.assertEqual(len(self.app.inspector.regions), 2)

    def test_command_follows_option_even_if_buttons_are_reordered(self):
        # O significado acompanha o botão: a primeira posição pode ser Configurações.
        self.app.front_menu.buttons.reverse()
        self.app.front_menu.commands.reverse()
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.scene, "settings")

    def test_volume_command_has_explicit_action_and_adjustment(self):
        self.app._execute_menu_command(
            MenuCommand(MenuAction.ADJUST_EFFECTS_VOLUME, adjustment=-1)
        )
        self.assertAlmostEqual(self.app.sounds.volume, 0.40)


if __name__ == "__main__":
    unittest.main()
