"""Reações mudam por acontecimento, sem oscilar ao desenhar ou esconder MERCY."""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from battle.flavor_text import BattleFlavor
from battle.controller import BattleController
from battle.attacks.result import AttackResult


class FlavorTextTests(unittest.TestCase):
    def test_reactions_are_stable_on_read_and_avoid_immediate_repetition(self):
        for enemy in ("frog", "knight", "skeleton"):
            flavor = BattleFlavor(enemy, random.Random(8))
            flavor.record_attack(10, 0.8)
            first = flavor.menu_lines("Enemy")
            for _ in range(20):
                self.assertEqual(flavor.menu_lines("Enemy"), first)
            flavor.record_attack(10, 0.8)
            self.assertNotEqual(flavor.menu_lines("Enemy"), first)

    def test_defense_hits_and_flawless_streak_follow_real_turns(self):
        controller = BattleController()
        controller.select_action("FIGHT")
        controller.resolve_attack(AttackResult((0.5,)))
        attack_line = controller.flavor.attack_line
        controller.finish_attack_result()
        controller.finish_defense()
        self.assertEqual(controller.flavor.flawless_streak, 1)
        self.assertIn("* " + attack_line, controller.dialogue_lines)
        controller.start_defense()
        controller.finish_defense()
        self.assertEqual(controller.flavor.flawless_streak, 2)
        controller.start_defense()
        controller.receive_enemy_hit(3)
        controller.finish_defense()
        self.assertEqual(controller.flavor.flawless_streak, 0)
        self.assertEqual(controller.defense_hits, 1)
        self.assertEqual(controller.player.current_hp, 17)

    def test_mercy_instructions_override_angry_reactions(self):
        controller = BattleController()
        controller.flavor.record_attack(10, 0.8)
        controller.flavor.record_defense(0)
        controller.act_convinced = True
        self.assertIn("MERCY", " ".join(controller.dialogue_lines))
        self.assertNotIn(
            controller.flavor.attack_line, " ".join(controller.dialogue_lines)
        )
