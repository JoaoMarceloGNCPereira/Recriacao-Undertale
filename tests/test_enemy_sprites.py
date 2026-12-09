"""Arte real encaixa sem distorção; dupla usa uma entidade e uma conversa."""

import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pygame
from ui.enemy_sprite import EnemySprite
from models.entities import Knight
from game import GameApp


class EnemySpriteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_real_assets_fit_compact_and_normal_frames_without_stretching(self):
        surface = pygame.Surface((640, 480))
        for enemy in ("frog", "knight", "skeleton"):
            sprite = EnemySprite(enemy)
            self.assertIsNotNone(sprite.image)
            for height in (112, 164):
                bounds = pygame.Rect(90, 40, 460, height)
                rect = sprite.draw(surface, bounds)
                self.assertTrue(bounds.contains(rect))
                self.assertEqual(rect.height, height)
                self.assertAlmostEqual(
                    rect.width / rect.height,
                    sprite.image.get_width() / sprite.image.get_height(),
                    delta=0.01,
                )

    def test_missing_asset_has_a_visible_fallback(self):
        with patch("ui.enemy_sprite.pygame.image.load", side_effect=FileNotFoundError):
            sprite = EnemySprite("frog")
        self.assertIsNone(sprite.image)
        bounds = pygame.Rect(10, 10, 90, 90)
        self.assertEqual(sprite.draw(pygame.Surface((120, 120)), bounds), bounds)

    def test_twins_keep_one_entity_hp_and_lazy_chat(self):
        with patch("models.entities.EnemyChatClient") as client:
            app = GameApp(start_scene="battle", enemy_key="knight")
            self.assertIsInstance(app.controller.enemy, Knight)
            self.assertIs(app.controller.enemy, app.controller.act_conversation.enemy)
            self.assertEqual(app.controller.enemy.max_hp, 180)
            self.assertEqual(app.controller.enemy.threshold, 70)
            self.assertIn("Cavaleiro 1:", app.controller.enemy.personality)
            self.assertIn("Cavaleiro 2:", app.controller.enemy.personality)
            app.draw()
            client.assert_not_called()
