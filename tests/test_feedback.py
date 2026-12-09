"""Feedback de ação: flash por tempo e sons curtos sem dependências externas."""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame

from game import GameApp
from audio.sound_effects import SoundEffects
from ui import theme


class FeedbackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.app = GameApp(start_scene="battle")
        self.app.battle_screen.sounds.play = Mock()

    def key(self, key, **attributes):
        self.app.process_event(
            pygame.event.Event(pygame.KEYDOWN, key=key, **attributes)
        )

    def open_inventory(self):
        self.app.battle_screen.menu.selected_index = 2
        self.key(pygame.K_RETURN)
        self.app.battle_screen.sounds.play.reset_mock()

    def test_successful_use_flashes_then_restores_and_consumes_only_once(self):
        self.open_inventory()
        self.app.controller.player.current_hp = 5
        item = self.app.controller.backpack.items[0]
        self.key(pygame.K_RETURN)
        self.key(pygame.K_RETURN, repeat=True)
        self.assertEqual(item.quantity, 2)
        self.assertEqual(self.app.controller.player.current_hp, 15)
        self.app.battle_screen.sounds.play.assert_called_once_with("success")
        self.app.draw()
        rect = self.app.battle_screen.inventory.row_rects[0]
        self.assertEqual(
            tuple(self.app.viewport.canvas.get_at(rect.topleft))[:3],
            theme.SUCCESS_FLASH,
        )
        self.app.update(0.3)
        self.app.draw()
        self.assertEqual(
            tuple(self.app.viewport.canvas.get_at(rect.topleft))[:3], theme.DARK
        )

    def test_rejected_use_is_red_does_not_consume_and_plays_error(self):
        self.open_inventory()
        self.key(pygame.K_RETURN)
        self.app.draw()
        self.assertEqual(self.app.controller.backpack.items[0].quantity, 3)
        self.assertFalse(self.app.battle_screen.inventory.flash_success)
        rect = self.app.battle_screen.inventory.row_rects[0]
        self.assertEqual(
            tuple(self.app.viewport.canvas.get_at(rect.topleft))[:3], theme.ERROR_FLASH
        )
        self.app.battle_screen.sounds.play.assert_called_once_with("error")

    def test_last_potion_disappears_without_flashing_the_next_item(self):
        self.open_inventory()
        used = self.app.controller.backpack.items[0]
        used.quantity = 1
        self.app.controller.player.current_hp = 5
        self.key(pygame.K_RETURN)
        self.app.draw()
        self.assertNotIn(used, self.app.controller.backpack.items)
        self.assertIsNot(
            self.app.battle_screen.inventory.flash_item,
            self.app.controller.backpack.items[0],
        )
        rect = self.app.battle_screen.inventory.row_rects[0]
        self.assertEqual(
            tuple(self.app.viewport.canvas.get_at(rect.topleft))[:3], theme.DARK
        )

    def test_menu_flash_restores_the_available_mercy_color(self):
        self.app.controller.act_convinced = True
        self.app.battle_screen.menu.selected_index = 3
        self.key(pygame.K_RETURN)
        self.app.draw()
        button = self.app.battle_screen.menu.buttons[3]
        self.assertEqual(
            tuple(self.app.viewport.canvas.get_at(button.rect.topleft))[:3],
            theme.BUTTON_FLASH,
        )
        self.app.battle_screen.sounds.play.assert_called_once_with("confirm")
        self.app.update(0.3)
        self.app.draw()
        self.assertEqual(
            tuple(self.app.viewport.canvas.get_at(button.rect.topleft))[:3],
            theme.MERCY_READY,
        )

    def test_inspection_does_not_play_action_sounds(self):
        self.open_inventory()
        self.key(pygame.K_F3)
        self.key(pygame.K_RETURN)
        self.app.battle_screen.sounds.play.assert_not_called()

    def test_local_effects_have_expected_duration_and_nonempty_audio(self):
        effects = SoundEffects()
        self.assertEqual(set(effects.sounds), {"confirm", "success", "error"})
        for name, duration in (("confirm", 0.926), ("success", 0.926), ("error", 0.14)):
            sound = effects.sounds[name]
            self.assertAlmostEqual(sound.get_length(), duration, places=3)
            self.assertTrue(any(sound.get_raw()))
            self.assertLessEqual(sound.get_volume(), SoundEffects.VOLUME)
        effects.play("success")
        effects.play("unknown")

    def test_missing_audio_device_does_not_prevent_game_feedback(self):
        with (
            patch("pygame.mixer.get_init", return_value=None),
            patch("pygame.mixer.init", side_effect=pygame.error("No audio device")),
        ):
            effects = SoundEffects()
            self.assertEqual(effects.sounds, {})
            effects.play("success")

    def test_unexpected_audio_format_can_run_silently(self):
        with patch("pygame.mixer.get_init", return_value=(44100, 32, 2)):
            effects = SoundEffects()
            self.assertEqual(effects.sounds, {})
            effects.play("confirm")


if __name__ == "__main__":
    unittest.main()
