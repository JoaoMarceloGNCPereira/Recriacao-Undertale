"""Inspetor de leitura: hitboxes corretas e nenhuma ação do jogo por acidente."""

import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame

from battle.controller import BattleState
from debug.inspector import DebugInspector
from game import GameApp


class DebugInspectorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.app = GameApp((1280, 720), start_scene="battle")

    def key(self, key, **attributes):
        self.app.process_event(
            pygame.event.Event(pygame.KEYDOWN, key=key, **attributes)
        )

    def point_at(self, point):
        viewport = self.app.viewport
        position = (
            round(
                viewport.display_rect.x + point[0] * viewport.display_rect.width / 640
            ),
            round(
                viewport.display_rect.y + point[1] * viewport.display_rect.height / 480
            ),
        )
        self.app.process_event(pygame.event.Event(pygame.MOUSEMOTION, pos=position))
        return position

    def open_inventory(self):
        self.app.battle_screen.menu.selected_index = 2
        self.key(pygame.K_RETURN)

    def test_toggle_does_not_open_menu_and_repeat_does_not_toggle_twice(self):
        self.key(pygame.K_F3)
        self.key(pygame.K_F3, repeat=True)
        self.assertTrue(self.app.inspector.enabled)
        self.assertEqual(self.app.controller.state, BattleState.PLAYER_MENU)
        self.key(pygame.K_F3)
        self.assertFalse(self.app.inspector.enabled)

    def test_nested_regions_pick_smallest_and_keep_parent_outline(self):
        inspector = DebugInspector()
        inspector.add("parent", (0, 0, 500, 300), {})
        inspector.add("child", (20, 20, 60, 30), {})
        self.assertEqual(
            [region["name"] for region in inspector.find_at((30, 30))],
            ["child", "parent"],
        )
        self.assertEqual(inspector.find_at(None), [])

    def test_button_hover_and_click_do_not_change_selection_in_dev_mode(self):
        self.key(pygame.K_F3)
        position = self.point_at(self.app.battle_screen.menu.buttons[2].rect.center)
        self.app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=position, button=1)
        )
        self.app.draw()
        self.assertEqual(self.app.battle_screen.menu.selected_index, 0)
        self.assertEqual(self.app.controller.state, BattleState.PLAYER_MENU)
        self.assertEqual(self.app.inspector.hovered["name"], "Button / ITEM")

    def test_invisible_menu_panel_is_inspectable_between_buttons(self):
        self.key(pygame.K_F3)
        self.point_at((165, 450))
        self.app.draw()
        self.assertEqual(
            self.app.inspector.hovered["name"], "Menu Panel (invisible border)"
        )
        self.assertEqual(self.app.inspector.hovered["attributes"]["border_width"], 0)

    def test_item_attributes_are_visible_without_consuming_or_selecting_it(self):
        self.open_inventory()
        self.key(pygame.K_F3)
        item = self.app.controller.backpack.items[1]
        before = dict(vars(item))
        position = self.point_at(self.app.battle_screen.inventory.row_rects[1].center)
        self.app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=position, button=1)
        )
        self.key(pygame.K_RETURN)
        self.app.draw()
        self.assertEqual(vars(item), before)
        self.assertEqual(self.app.battle_screen.inventory.selected_index, 0)
        self.assertEqual(
            self.app.inspector.hovered["attributes"]["strength_points"], 10
        )
        self.assertEqual(self.app.inspector.hovered["attributes"]["quantity"], 2)
        self.assertFalse(
            self.app.inspector.tooltip_rect.colliderect(
                self.app.inspector.hovered["rect"]
            )
        )

    def test_only_visible_inventory_page_is_collected(self):
        self.open_inventory()
        self.key(pygame.K_RIGHT)
        self.key(pygame.K_F3)
        self.app.draw()
        names = [region["name"] for region in self.app.inspector.regions]
        self.assertTrue(any(name.startswith("Weapon /") for name in names))
        self.assertFalse(any(name.startswith("Potion /") for name in names))

    def test_act_text_and_input_are_inspectable_and_typing_is_blocked(self):
        self.app.battle_screen.menu.selected_index = 1
        self.key(pygame.K_RETURN)
        self.app.process_event(pygame.event.Event(pygame.TEXTINPUT, text="Um rascunho"))
        self.key(pygame.K_F3)
        self.app.process_event(pygame.event.Event(pygame.TEXTINPUT, text="nao inserir"))
        self.key(pygame.K_RETURN)
        self.point_at(self.app.battle_screen.text_input.rect.center)
        self.app.draw()
        self.assertEqual(self.app.inspector.hovered["name"], "TextInput")
        self.assertEqual(self.app.battle_screen.text_input.text, "Um rascunho")
        self.assertFalse(self.app.controller.act_conversation.busy)
        self.assertEqual(self.app.controller.state, BattleState.ACT_INPUT)
        self.point_at(self.app.battle_screen.dialogue.rect.center)
        self.app.draw()
        self.assertEqual(self.app.inspector.hovered["name"], "TextBox")
        self.key(pygame.K_F3)
        self.app.process_event(pygame.event.Event(pygame.TEXTINPUT, text="`"))
        self.assertEqual(self.app.battle_screen.text_input.text, "Um rascunho`")

    def test_letterbox_has_no_target_and_resize_keeps_mouse_mapping(self):
        self.key(pygame.K_F3)
        self.app.process_event(pygame.event.Event(pygame.MOUSEMOTION, pos=(0, 0)))
        self.app.draw()
        self.assertIsNone(self.app.inspector.hovered)
        for size in ((640, 480), (960, 720), (800, 900)):
            self.app.window = pygame.display.set_mode(size, pygame.RESIZABLE)
            self.app.viewport.resize(size)
            self.point_at(self.app.battle_screen.menu.buttons[0].rect.center)
            self.app.draw()
            self.assertEqual(self.app.inspector.hovered["name"], "Button / FIGHT")

    def test_tooltip_stays_on_canvas_near_corners(self):
        inspector = self.app.inspector
        inspector.enabled = True
        for point in ((6, 6), (632, 6), (6, 472), (632, 472)):
            inspector.regions.clear()
            rect = pygame.Rect(point[0] - 3, point[1] - 3, 6, 6)
            inspector.add("Corner", rect, {"test": True})
            inspector.draw(
                self.app.viewport.canvas, point, self.app.battle_screen.fonts
            )
            self.assertTrue(
                self.app.viewport.canvas.get_rect().contains(inspector.tooltip_rect)
            )
            self.assertFalse(inspector.tooltip_rect.colliderect(rect))

    def test_quit_still_works_in_dev_mode(self):
        self.key(pygame.K_F3)
        self.app.process_event(pygame.event.Event(pygame.QUIT))
        self.assertFalse(self.app.running)


if __name__ == "__main__":
    unittest.main()
