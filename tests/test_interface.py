"""Contratos da interface: layout, coordenadas, seleção e troca de estado."""

import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame

from battle.controller import BattleState
from game import GameApp
from ui.layout import BattleLayout
from ui.viewport import Viewport


class LayoutTests(unittest.TestCase):
    def test_buttons_stay_inside_menu_and_share_spacing(self):
        layout = BattleLayout()
        rects = layout.button_rects
        self.assertEqual(len(rects), 4)
        self.assertTrue(
            all(layout.menu_panel.content_rect.contains(rect) for rect in rects)
        )
        self.assertEqual({rect.width for rect in rects}, {120})
        self.assertEqual(
            [right.left - left.right for left, right in zip(rects, rects[1:])], [32] * 3
        )
        self.assertLess(layout.dialogue_panel.rect.bottom, layout.status_rect.top)
        self.assertLess(layout.status_rect.bottom, layout.menu_panel.rect.top)

    def test_mouse_coordinates_follow_window_scale_and_offset(self):
        layout = BattleLayout()
        for size in ((640, 480), (960, 720), (1280, 720), (800, 900), (320, 240)):
            with self.subTest(size=size):
                viewport = Viewport(size)
                for rect in layout.button_rects:
                    x, y = rect.center
                    window_point = (
                        viewport.display_rect.x + x * viewport.display_rect.width / 640,
                        viewport.display_rect.y
                        + y * viewport.display_rect.height / 480,
                    )
                    actual = viewport.to_logical(window_point)
                    self.assertAlmostEqual(actual[0], x)
                    self.assertAlmostEqual(actual[1], y)
                if viewport.display_rect.x or viewport.display_rect.y:
                    self.assertIsNone(viewport.to_logical((0, 0)))


class InteractionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.app = GameApp((1280, 720), start_scene="battle")

    def key(self, key):
        self.app.process_event(pygame.event.Event(pygame.KEYDOWN, key=key))

    def test_keyboard_wrap_confirm_and_back(self):
        self.key(pygame.K_LEFT)
        self.assertEqual(self.app.battle_screen.menu.selected_action, "MERCY")
        self.key(pygame.K_RIGHT)
        self.assertEqual(self.app.battle_screen.menu.selected_action, "FIGHT")
        self.key(pygame.K_RIGHT)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.controller.state, BattleState.ACT_INPUT)
        self.assertEqual(self.app.controller.action, "ACT")
        self.key(pygame.K_RIGHT)  # A prévia não deve responder à navegação do menu.
        self.assertEqual(self.app.battle_screen.menu.selected_action, "ACT")
        self.key(pygame.K_ESCAPE)
        self.assertEqual(self.app.controller.state, BattleState.PLAYER_MENU)

    def test_scaled_click_uses_drawn_button_and_ignores_bars(self):
        self.app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(0, 0), button=1)
        )
        self.assertEqual(self.app.controller.state, BattleState.PLAYER_MENU)
        viewport = self.app.viewport
        x, y = self.app.battle_screen.menu.buttons[2].rect.center
        point = (
            round(viewport.display_rect.x + x * viewport.display_rect.width / 640),
            round(viewport.display_rect.y + y * viewport.display_rect.height / 480),
        )
        self.app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=point, button=1)
        )
        self.assertEqual(self.app.controller.action, "ITEM")

    def test_rendering_after_resize_and_quit(self):
        for size in ((640, 480), (1280, 720), (800, 900)):
            self.app.window = pygame.display.set_mode(size, pygame.RESIZABLE)
            self.app.draw()
            self.assertTrue(
                self.app.window.get_rect().contains(self.app.viewport.display_rect)
            )
        self.app.process_event(pygame.event.Event(pygame.QUIT))
        self.assertFalse(self.app.running)

    def test_right_click_returns_without_closing_window(self):
        self.key(pygame.K_RETURN)
        self.app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(640, 450), button=3)
        )
        self.assertEqual(self.app.controller.state, BattleState.PLAYER_MENU)
        self.assertTrue(self.app.running)
        self.app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(640, 450), button=3)
        )
        self.assertEqual(self.app.controller.state, BattleState.PLAYER_MENU)

    def test_preview_pages_can_be_read_and_finished(self):
        # FIGHT agora abre o minijogo; leitura continua sendo testada no ACT.
        self.key(pygame.K_RIGHT)
        self.key(pygame.K_RETURN)
        self.app.controller.state = BattleState.ACT_RESPONSE
        self.app.controller.act_turn_spent = True
        box = self.app.battle_screen.dialogue
        box.set_text("Um texto longo para reler as paginas de demonstracao. " * 12)
        self.assertGreater(len(box.pages), 1)
        self.app.update(0.1)
        self.assertGreater(box.visible_characters, 0)
        self.assertFalse(box.page_complete)
        self.key(pygame.K_RETURN)
        self.assertTrue(box.page_complete)
        self.assertEqual(box.page_index, 0)
        self.key(pygame.K_RETURN)
        self.assertEqual(box.page_index, 1)
        self.key(pygame.K_LEFT)
        self.assertEqual(box.page_index, 0)
        for _ in range(len(box.pages) * 2 + 1):
            if self.app.controller.state == BattleState.ACT_INPUT:
                break
            self.key(pygame.K_RETURN)
        self.assertEqual(self.app.controller.state, BattleState.ENEMY_ATTACK)

    def test_click_completes_dialogue_only_inside_panel(self):
        self.key(pygame.K_RIGHT)
        self.key(pygame.K_RETURN)
        self.app.controller.state = BattleState.ACT_RESPONSE
        self.app.battle_screen.dialogue.set_text("Uma resposta para testar a leitura.")
        box = self.app.battle_screen.dialogue
        self.app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(0, 0), button=1)
        )
        self.assertFalse(box.page_complete)
        self.app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(640, 450), button=1)
        )
        self.assertTrue(box.page_complete)
        self.assertEqual(self.app.controller.state, BattleState.ACT_RESPONSE)


if __name__ == "__main__":
    unittest.main()
