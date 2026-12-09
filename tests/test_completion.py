"""Rendição por força e leitura de respostas cujo turno já foi consumido."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from battle.controller import BattleController, BattleState
from battle.attacks.result import AttackResult


class CompletionTests(unittest.TestCase):
    def test_frog_and_twins_offer_mercy_by_strength_without_ai(self):
        for enemy, hp in (("frog", 25), ("knight", 36)):
            controller = BattleController(enemy_key=enemy)
            controller.enemy.current_hp = hp + 1
            controller.select_action("FIGHT")
            controller.resolve_attack(AttackResult((0.5,)))
            controller.finish_attack_result()
            self.assertEqual(controller.state, BattleState.PLAYER_MENU)
            self.assertTrue(controller.mercy_available)
            self.assertFalse(controller.act_convinced)
            self.assertIsNone(controller.enemy._chat_client)
            controller.select_action("MERCY")
            self.assertTrue(controller.spare_enemy())
            self.assertEqual(controller.victory_reason, "spared")

    def test_archmage_remains_firm_and_dead_enemies_cannot_be_spared(self):
        controller = BattleController(enemy_key="skeleton")
        controller.enemy.current_hp = 1
        self.assertFalse(controller.mercy_available)
        controller.act_convinced = True
        self.assertTrue(controller.mercy_available)
        controller.enemy.current_hp = 0
        self.assertFalse(controller.mercy_available)

    def test_reading_old_act_reply_does_not_charge_a_second_defense(self):
        controller = BattleController()
        controller.state = BattleState.ACT_RESPONSE
        controller.act_has_response = True
        controller.act_turn_spent = True
        controller.return_to_menu()
        self.assertEqual(controller.state, BattleState.ENEMY_ATTACK)
        controller.finish_defense()
        controller.select_action("ACT")
        self.assertEqual(controller.state, BattleState.ACT_RESPONSE)
        controller.finish_act_reading()
        self.assertEqual(controller.state, BattleState.ACT_INPUT)
