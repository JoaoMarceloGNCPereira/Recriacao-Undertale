"""Música local e efeitos: teste com áudio virtual, sem rede e sem API."""

import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame

from game import GameApp
from audio.music import MusicPlayer
from audio.sound_effects import SoundEffects


class MusicTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def tearDown(self):
        pygame.mixer.music.stop()

    def test_all_four_provided_mp3_files_can_be_loaded_and_played(self):
        music = MusicPlayer()
        self.assertEqual(
            music.TRACK_NUMBERS,
            {"menu": "01", "frog": "06", "knight": "59", "skeleton": "46"},
        )
        self.assertEqual(set(music.tracks), set(music.TRACK_NUMBERS))
        for theme, number in music.TRACK_NUMBERS.items():
            self.assertIn(f" - {number} ", music.tracks[theme].name)
            self.assertTrue(music.play(theme), music.last_error)
            self.assertTrue(pygame.mixer.music.get_busy())
            self.assertAlmostEqual(
                pygame.mixer.music.get_volume(), music.VOLUME, places=2
            )

    def test_same_theme_does_not_restart_stream(self):
        music = MusicPlayer()
        with patch("pygame.mixer.music.load", wraps=pygame.mixer.music.load) as load:
            self.assertTrue(music.play("menu"))
            for _ in range(10):
                music.play("menu")
            load.assert_called_once()

    def test_opening_act_and_returning_keeps_enemy_theme(self):
        app = GameApp(start_scene="battle")
        self.assertEqual(app.music.current_theme, "frog")
        app.battle_screen.menu.selected_index = 1
        app.process_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        self.assertEqual(app.music.current_theme, "frog")
        app.process_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        self.assertEqual(app.music.current_theme, "frog")
        app.process_event(pygame.event.Event(pygame.QUIT))
        self.assertFalse(pygame.mixer.music.get_busy())

    def test_effect_can_play_without_stopping_music(self):
        music = MusicPlayer()
        music.play("frog")
        effects = SoundEffects()
        effects.play("confirm")
        self.assertTrue(pygame.mixer.music.get_busy())
        self.assertTrue(effects.sounds["confirm"].get_num_channels() > 0)
        effects.sounds["confirm"].stop()

    def test_missing_music_and_missing_audio_do_not_crash(self):
        with tempfile.TemporaryDirectory() as folder:
            music = MusicPlayer(Path(folder))
            self.assertFalse(music.play("frog"))
            self.assertTrue(music.last_error)
        with patch("pygame.mixer.get_init", return_value=None):
            self.assertFalse(MusicPlayer().play("menu"))

    def test_invalid_music_is_not_reloaded_every_frame(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test - 01 Broken.mp3"
            path.write_bytes(b"not audio")
            music = MusicPlayer(Path(folder))
            with patch(
                "pygame.mixer.music.load", wraps=pygame.mixer.music.load
            ) as load:
                self.assertFalse(music.play("menu"))
                self.assertFalse(music.play("menu"))
                load.assert_called_once()

    def test_unknown_theme_falls_back_to_menu(self):
        music = MusicPlayer()
        self.assertTrue(music.play("unknown"))
        self.assertEqual(music.current_theme, "menu")

    def test_missing_click_files_use_generated_fallback(self):
        with (
            tempfile.TemporaryDirectory() as folder,
            patch("audio.sound_effects.resource_path", return_value=Path(folder)),
        ):
            effects = SoundEffects()
            self.assertAlmostEqual(
                effects.sounds["confirm"].get_length(), 0.06, places=3
            )
            self.assertAlmostEqual(
                effects.sounds["success"].get_length(), 0.10, places=3
            )


if __name__ == "__main__":
    unittest.main()
