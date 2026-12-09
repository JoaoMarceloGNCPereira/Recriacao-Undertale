"""Regras dos itens existentes e navegação da mochila/MERCY, sem rede."""

import os
import sys
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame

from models.items import Backpack, Item, ItemFactory, Potion, Weapon
from battle.controller import BattleController, BattleState
from game import GameApp
from ui import theme


class InventoryRulesTests(unittest.TestCase):
    def setUp(self):
        self.controller = BattleController()
        self.controller.select_action("ITEM")
        self.creator = ItemFactory()

    def test_existing_constructors_and_factories_keep_working(self):
        item = Item("Stone", 1, 1, 1, 1, "A stone")
        potion = self.creator.create_potion("healing", 10, 1)
        sword = self.creator.create_sword("Sword", 1, 1, 1, "", 10, 5)
        bow = self.creator.create_bow("Bow", 1, 1, 1, "", 10, 5)
        staff = self.creator.create_magic_staff("Staff", 1, 1, 1, "", 10, 5)
        self.assertEqual(item.quantity, 1)
        self.assertIsInstance(potion, Potion)
        self.assertTrue(
            all(isinstance(weapon, Weapon) for weapon in (sword, bow, staff))
        )
        self.assertEqual(
            [weapon.weapon_type for weapon in (sword, bow, staff)],
            ["sword", "bow", "staff"],
        )

    def test_healing_is_limited_to_max_hp_and_consumes_one(self):
        data = self.controller
        potion = data.backpack.items[0]
        data.player.current_hp = 17
        data.use_inventory_item(0)
        self.assertEqual(data.player.current_hp, 20)
        self.assertEqual(potion.quantity, 2)
        self.assertEqual(potion.durability, 1)

    def test_full_hp_does_not_waste_healing_potion(self):
        data = self.controller
        potion = data.backpack.items[0]
        self.assertIn("guardada", data.use_inventory_item(0))
        self.assertEqual(potion.quantity, 3)

    def test_special_potion_applies_all_effects_and_last_unit_disappears(self):
        data = self.controller
        potion = self.creator.create_potion("special", 20, 1, 5, 3, 2)
        data.backpack = Backpack([potion])
        data.player.current_hp = 10
        data.use_inventory_item(0)
        self.assertEqual(data.player.current_hp, 15)
        self.assertEqual(data.player.strength_bonus, 3)
        self.assertEqual(data.player.defense_bonus, 2)
        self.assertEqual(data.backpack.items, [])
        self.assertIn("Nenhum", data.use_inventory_item(0))

    def test_equipping_swapping_and_unequipping_reuse_same_weapon_objects(self):
        data = self.controller
        sword, bow = data.backpack.items[3:5]
        original_count = len(data.backpack.items)
        self.assertEqual(data.backpack.attack_type, "sword")
        data.use_inventory_item(3)
        self.assertIs(data.backpack.equipped_weapon, sword)
        data.use_inventory_item(4)
        self.assertIs(data.backpack.equipped_weapon, bow)
        self.assertEqual(data.backpack.attack_type, "bow")
        data.use_inventory_item(4)
        self.assertIsNone(data.backpack.equipped_weapon)
        self.assertEqual(data.backpack.attack_type, "sword")
        self.assertEqual(len(data.backpack.items), original_count)
        self.assertEqual(bow.durability, 0.6)

    def test_broken_weapon_and_zero_total_durability_are_safe(self):
        data = self.controller
        sword = data.backpack.items[3]
        sword.durability = 0
        self.assertIn("quebrada", data.use_inventory_item(3))
        self.assertIsNone(data.backpack.equipped_weapon)
        sword.max_durability = 0
        self.assertEqual(sword.durability_ratio, 0)

    def test_generic_item_is_inspectable_without_being_consumed(self):
        data = self.controller
        item = data.backpack.items[-1]
        self.assertIn(
            "nao tem uso", data.use_inventory_item(len(data.backpack.items) - 1)
        )
        self.assertEqual(item.quantity, 4)

    def test_removing_equipped_weapon_clears_reference(self):
        backpack = self.controller.backpack
        sword = backpack.items[3]
        backpack.equip_weapon(sword)
        backpack.remove_item(sword)
        self.assertIsNone(backpack.equipped_weapon)
        self.assertEqual(backpack.attack_type, "sword")
        self.assertEqual(Backpack().items, [])

    def test_items_cannot_be_used_outside_inventory_state(self):
        data = self.controller
        data.return_to_menu()
        data.player.current_hp = 10
        data.use_inventory_item(0)
        self.assertEqual(data.player.current_hp, 10)
        self.assertEqual(data.backpack.items[0].quantity, 3)


class InventoryAndMercyScreenTests(unittest.TestCase):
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

    def open_action(self, index):
        self.app.battle_screen.menu.selected_index = index
        self.key(pygame.K_RETURN)

    def click(self, point, button=1):
        viewport = self.app.viewport
        position = (
            round(
                viewport.display_rect.x + point[0] * viewport.display_rect.width / 640
            ),
            round(
                viewport.display_rect.y + point[1] * viewport.display_rect.height / 480
            ),
        )
        self.app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=position, button=button)
        )

    def test_pages_select_and_equip_with_keyboard(self):
        self.open_action(2)
        self.assertEqual(self.app.controller.state, BattleState.ITEM_MENU)
        self.key(pygame.K_RIGHT)
        self.assertEqual(self.app.battle_screen.inventory.page_index, 1)
        self.key(pygame.K_DOWN)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.controller.backpack.attack_type, "bow")
        self.key(pygame.K_ESCAPE)
        self.open_action(0)
        self.assertIn("BOW", " ".join(self.app.controller.dialogue_lines))

    def test_scaled_mouse_click_changes_page_and_equips_weapon(self):
        self.open_action(2)
        inventory = self.app.battle_screen.inventory
        self.click(inventory.next_rect.center)
        self.assertEqual(inventory.page_index, 1)
        self.click(inventory.row_rects[0].center)
        self.assertIs(
            self.app.controller.backpack.equipped_weapon,
            self.app.controller.backpack.items[3],
        )
        self.click((300, 290), button=3)
        self.assertEqual(self.app.controller.state, BattleState.PLAYER_MENU)

    def test_last_potion_and_empty_inventory_keep_selection_valid(self):
        self.app.controller.backpack = Backpack(
            [ItemFactory().create_potion("healing", 1, 1)]
        )
        self.app.controller.player.current_hp = 10
        self.open_action(2)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.controller.backpack.items, [])
        self.assertEqual(self.app.battle_screen.inventory.selected_index, 0)
        self.key(pygame.K_RETURN)
        self.key(pygame.K_RIGHT)
        self.app.draw()
        self.assertEqual(self.app.controller.player.current_hp, 20)

    def test_inventory_can_render_long_names_and_resized_windows(self):
        self.open_action(2)
        self.app.controller.backpack.items[0].name = "Very Long Potion Name " * 30
        for size in ((640, 480), (1280, 720), (800, 900)):
            self.app.window = pygame.display.set_mode(size, pygame.RESIZABLE)
            self.app.draw()

    def test_mercy_requires_acceptance_and_confirmation_then_locks_victory(self):
        self.open_action(3)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.controller.state, BattleState.MERCY_MENU)
        self.assertFalse(self.app.controller.mercy_available)
        self.key(pygame.K_ESCAPE)
        self.app.controller.act_convinced = True
        self.app.update(
            0.3
        )  # A cor de confirmação é temporária; depois volta ao verde.
        self.app.draw()
        border = self.app.battle_screen.menu.buttons[3].rect.topleft
        self.assertEqual(
            tuple(self.app.viewport.canvas.get_at(border))[:3], theme.MERCY_READY
        )
        self.open_action(3)
        self.assertEqual(self.app.controller.state, BattleState.MERCY_MENU)
        self.click(self.app.battle_screen.dialogue.rect.center)
        self.assertEqual(self.app.controller.state, BattleState.VICTORY)
        finished_controller = self.app.controller
        self.key(pygame.K_ESCAPE)
        self.assertEqual(self.app.scene, "enemies")
        finished_controller.select_action("ITEM")
        self.assertEqual(finished_controller.state, BattleState.VICTORY)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.scene, "battle")
        self.assertIsNot(self.app.controller, finished_controller)
        self.app.update(10)
        self.app.draw()


if __name__ == "__main__":
    unittest.main()
