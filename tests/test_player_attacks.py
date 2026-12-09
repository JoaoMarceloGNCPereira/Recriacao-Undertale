"""Precisão, projéteis e fluxo de FIGHT sem chamadas à IA."""

import os
import random
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame

from battle.attacks.axe_attack import AxeAttack
from battle.attacks.bow_attack import BowAttack
from battle.attacks.staff_attack import StaffAttack
from battle.attacks.sword_attack import SwordAttack
from battle.attacks.result import AttackResult
from battle.attacks.base import precision
from battle.act_conversation import ActConversation
from battle.controller import BattleController, BattleState
from battle.damage import calculate_attack_damage
from game import GameApp
from models.entities import Frog


class AttackMechanicsTests(unittest.TestCase):
    area = pygame.Rect(46, 240, 548, 114)

    def test_precision_and_default_damage_reward_center_without_random_misses(self):
        self.assertEqual(precision(0, 10), 1)
        self.assertEqual(precision(20, 10), 0)
        self.assertEqual(precision(-5, 10), 0.5)
        self.assertEqual(calculate_attack_damage(0, None, 100), 0)
        self.assertEqual(calculate_attack_damage(0.5, None, 0), 9)
        self.assertEqual(calculate_attack_damage(1, None, 0), 24)
        self.assertEqual(calculate_attack_damage(0.5, None, 3), 12)

    def test_sword_center_and_edge_and_one_confirmation(self):
        attack = SwordAttack(self.area)
        attack.pointer_x = self.area.centerx
        attack.fire()
        attack.pointer_x = self.area.left
        attack.fire()
        self.assertEqual(attack.result.accuracy, 1)
        edge = SwordAttack(self.area)
        edge.fire()
        self.assertEqual(edge.result.accuracy, 0)

    def test_all_weapons_timeout_and_do_not_run_forever(self):
        for attack_class in (SwordAttack, BowAttack, AxeAttack, StaffAttack):
            with self.subTest(weapon=attack_class.__name__):
                attack = attack_class(self.area)
                attack.update(6)
                self.assertEqual(attack.result.accuracy, 0)
                self.assertEqual(len(attack.result.scores), attack.shot_count)

    def test_bow_scores_visible_aim_including_drift(self):
        attack = BowAttack(self.area, random.Random(1))
        attack.drift.update(5, 0)
        attack.aim_position = attack.target - attack.drift
        attack.fire()
        self.assertEqual(attack.result.accuracy, 1)
        self.assertEqual(attack.impact, attack.target)

    def test_bow_random_motion_stays_inside_and_has_bounded_speed(self):
        attack = BowAttack(self.area, random.Random(3))
        for _ in range(240):
            previous = attack.target.copy()
            attack.update(1 / 60)
            self.assertLessEqual(
                attack.target.distance_to(previous), attack.target_speed / 60 + 0.001
            )
            self.assertTrue(
                self.area.contains(
                    pygame.Rect(
                        attack.target.x - attack.radius,
                        attack.target.y - attack.radius,
                        attack.radius * 2,
                        attack.radius * 2,
                    )
                )
            )

    def test_axe_scores_at_arrival_not_at_launch_and_does_not_tunnel(self):
        attack = AxeAttack(self.area)
        launch_target_y = attack.target_y
        attack.fire()
        attack.update(2)
        self.assertIsNotNone(attack.result)
        self.assertNotEqual(launch_target_y, attack.target_y)
        expected = precision(
            attack.position.y - attack.target_y, attack.target_half_height
        )
        self.assertAlmostEqual(attack.result.accuracy, expected)
        self.assertEqual(attack.position.x, attack.target_x)

    def test_frame_rates_produce_equivalent_axe_results(self):
        attacks = [AxeAttack(self.area), AxeAttack(self.area)]
        for attack, frame_time in zip(attacks, (1 / 30, 1 / 120)):
            attack.fire()
            for _ in range(round(2 / frame_time)):
                attack.update(frame_time)
        self.assertAlmostEqual(
            attacks[0].result.accuracy, attacks[1].result.accuracy, places=6
        )

    def test_staff_has_five_targets_and_three_independent_scores(self):
        attack = StaffAttack(self.area)
        self.assertEqual(len(attack.targets), 5)
        self.assertGreater(attack.targets[0].radius, attack.targets[-1].radius)
        for target in attack.targets:
            target.x = target.start_x = attack.staff_x
            target.speed = 0
        attack.fire()
        attack.fire()  # Não cria uma segunda rajada.
        self.assertEqual(len(attack.projectiles), 3)
        attack.update(2)
        self.assertTrue(all(projectile.finished for projectile in attack.projectiles))
        self.assertEqual(len(attack.result.scores), 3)
        self.assertAlmostEqual(attack.result.accuracy, sum(attack.result.scores) / 3)
        self.assertEqual(attack.result.scores[1], 1)
        self.assertGreater(attack.result.accuracy, 0)
        self.assertEqual(attack.result.distinct_targets, 1)
        self.assertEqual(attack.result.target_bonus, 0)

    def test_staff_real_collisions_record_two_different_targets(self):
        attack = StaffAttack(self.area)
        for target in attack.targets:
            target.start_x = target.x = self.area.left + 60
            target.speed = 0
        attack.targets[4].start_x = attack.targets[4].x = attack.staff_x + 13
        attack.targets[3].start_x = attack.targets[3].x = attack.staff_x - 10
        attack.fire()
        attack.update(2)
        self.assertEqual(attack.result.target_hits, (3, 4, 4))
        self.assertEqual(attack.result.target_bonus, 0.1)

    def test_staff_can_miss_lower_target_and_hit_upper_one(self):
        attack = StaffAttack(self.area)
        for target in attack.targets:
            target.start_x = target.x = self.area.left + 60
            target.speed = 0
        attack.targets[0].start_x = attack.targets[0].x = attack.staff_x
        attack.fire()
        attack.update(2)
        self.assertEqual(attack.projectiles[1].position.y, attack.targets[0].y)
        self.assertEqual(attack.projectiles[1].score, 1)
        self.assertEqual(attack.projectiles[1].target_index, 0)

    def test_movement_stops_after_key_release_or_pause(self):
        for attack_class, key, attribute in (
            (AxeAttack, pygame.K_DOWN, "position"),
            (StaffAttack, pygame.K_RIGHT, "staff_x"),
        ):
            attack = attack_class(self.area)
            attack.handle_event(pygame.event.Event(pygame.KEYDOWN, key=key))
            attack.update(0.1)
            attack.release_controls()
            before = attack.position.y if attribute == "position" else attack.staff_x
            attack.update(0.1)
            after = attack.position.y if attribute == "position" else attack.staff_x
            self.assertEqual(before, after)


class CombatRulesTests(unittest.TestCase):
    def test_fighting_does_not_create_api_client_and_shares_enemy_with_act(self):
        with patch("models.entities.EnemyChatClient") as client:
            controller = BattleController()
            controller.select_action("FIGHT")
            controller.resolve_attack(AttackResult((0.5,)))
            self.assertIs(controller.enemy, controller.act_conversation.enemy)
            self.assertEqual(controller.enemy.current_hp, 91)
            client.assert_not_called()

    def test_damage_and_wear_are_applied_once_and_breaking_unequips(self):
        controller = BattleController()
        weapon = controller.backpack.items[3]
        weapon.durability = 0.05
        controller.backpack.equip_weapon(weapon)
        controller.select_action("FIGHT")
        controller.resolve_attack(AttackResult((1,)))
        hp = controller.enemy.current_hp
        self.assertFalse(controller.resolve_attack(AttackResult((1,))))
        self.assertEqual(controller.enemy.current_hp, hp)
        self.assertEqual(weapon.durability, 0)
        self.assertIsNone(controller.backpack.equipped_weapon)
        self.assertEqual(controller.backpack.attack_type, "sword")

    def test_cancel_before_shot_does_not_wear_weapon_or_damage_enemy(self):
        controller = BattleController()
        weapon = controller.backpack.items[3]
        controller.backpack.equip_weapon(weapon)
        controller.select_action("FIGHT")
        controller.return_to_menu()
        self.assertEqual(controller.enemy.current_hp, controller.enemy.max_hp)
        self.assertEqual(weapon.durability, 0.85)

    def test_lethal_hit_waits_for_result_then_locks_combat_victory(self):
        controller = BattleController()
        controller.enemy.current_hp = 1
        controller.select_action("FIGHT")
        controller.resolve_attack(AttackResult((1,)))
        self.assertEqual(controller.enemy.current_hp, 0)
        self.assertEqual(controller.attack_damage, 1)
        self.assertEqual(controller.state, BattleState.ATTACK_RESULT)
        controller.return_to_menu()
        self.assertEqual(controller.state, BattleState.ATTACK_RESULT)
        controller.finish_attack_result()
        self.assertEqual(controller.state, BattleState.VICTORY)
        self.assertEqual(controller.victory_reason, "defeated")
        self.assertIn("derrotado", " ".join(controller.dialogue_lines))
        controller.select_action("ACT")
        self.assertEqual(controller.state, BattleState.VICTORY)

    def test_act_receives_hp_snapshot_and_fighting_never_resets_chat(self):
        enemy = Frog()
        enemy.try_to_convince = Mock(return_value=("Ola", 10, False))
        conversation = ActConversation(enemy=enemy)
        conversation.send_message("Oi", 25, 100)
        enemy.current_hp = 5
        conversation._worker.join(timeout=1)
        enemy.try_to_convince.assert_called_once_with("Oi", 25, 100)
        self.assertEqual(conversation.get_completed_response()["dialogue"], "Ola")


class AttackScreenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.app = GameApp((1280, 720), start_scene="battle")

    def key(self, key, event_type=pygame.KEYDOWN, **attributes):
        self.app.process_event(pygame.event.Event(event_type, key=key, **attributes))

    def open_attack(self, weapon_type="sword"):
        if weapon_type != "sword":
            weapon = next(
                item
                for item in self.app.controller.backpack.items
                if getattr(item, "weapon_type", None) == weapon_type
            )
            self.app.controller.backpack.equip_weapon(weapon)
        self.key(pygame.K_RETURN)
        return self.app.battle_screen.attack_view.attack

    def test_opening_fight_does_not_fire_and_repeat_does_not_attack(self):
        attack = self.open_attack()
        self.assertFalse(attack.fired)
        self.key(pygame.K_RETURN, repeat=True)
        self.assertFalse(attack.fired)
        self.key(pygame.K_ESCAPE)
        self.assertEqual(self.app.controller.state, BattleState.PLAYER_MENU)

    def test_sword_damage_result_delay_and_return_to_menu(self):
        attack = self.open_attack()
        attack.pointer_x = attack.rect.centerx
        self.key(pygame.K_RETURN)
        self.app.update(0.01)
        self.assertEqual(self.app.controller.enemy.current_hp, 76)
        self.assertEqual(self.app.controller.state, BattleState.ATTACK_RESULT)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.controller.state, BattleState.ATTACK_RESULT)
        self.app.update(0.7)
        self.key(pygame.K_RETURN)
        self.assertEqual(self.app.controller.state, BattleState.ENEMY_ATTACK)

    def test_fired_axe_cannot_be_cancelled_and_focus_and_inspector_pause_it(self):
        attack = self.open_attack("axe")
        self.key(pygame.K_RETURN)
        self.key(pygame.K_ESCAPE)
        self.assertEqual(self.app.controller.state, BattleState.PLAYER_ATTACK)
        self.key(pygame.K_F3)
        self.app.update(2)
        self.assertEqual(attack.elapsed, 0)
        self.app.draw()
        self.assertTrue(
            any(region["name"] == "Axe target" for region in self.app.inspector.regions)
        )
        self.key(pygame.K_F3)
        self.app.process_event(pygame.event.Event(pygame.WINDOWFOCUSLOST))
        self.app.update(2)
        self.assertEqual(attack.elapsed, 0)
        self.app.process_event(pygame.event.Event(pygame.WINDOWFOCUSGAINED))
        self.app.update(0.1)
        self.assertGreater(attack.elapsed, 0)

    def test_bow_uses_keys_instead_of_mouse_and_ignores_outside_click(self):
        attack = self.open_attack("bow")
        initial = attack.aim_position.copy()
        self.app.process_event(pygame.event.Event(pygame.MOUSEMOTION, pos=(700, 450)))
        self.assertEqual(attack.aim_position, initial)
        self.key(pygame.K_LEFT)
        self.app.update(0.1)
        self.key(pygame.K_LEFT, pygame.KEYUP)
        self.assertLess(attack.aim_position.x, initial.x)
        self.app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(0, 0), button=1)
        )
        self.assertFalse(attack.fired)
        attack.aim_position = attack.target - attack.drift
        self.key(pygame.K_RETURN)
        self.assertAlmostEqual(attack.result.accuracy, 1)

    def test_staff_bonus_counts_different_targets_not_repeated_hits(self):
        same = AttackResult((0.5, 0.5, 0.5), (1, 1, 1))
        two = AttackResult((0.5, 0.5, 0.5), (1, 2, 1))
        three = AttackResult((0.5, 0.5, 0.5), (0, 2, 4))
        self.assertEqual(same.target_bonus, 0)
        self.assertEqual(two.target_bonus, 0.1)
        self.assertEqual(three.target_bonus, 0.2)
        self.assertGreater(
            calculate_attack_damage(three.accuracy, None, 0, three.target_bonus),
            calculate_attack_damage(same.accuracy, None, 0, same.target_bonus),
        )

    def test_every_weapon_renders_resizes_and_restores_clip(self):
        for weapon_type in ("sword", "bow", "axe", "staff"):
            self.app.start_battle("skeleton")
            self.open_attack(weapon_type)
            for size in ((640, 480), (1280, 720), (800, 900)):
                self.app.window = pygame.display.set_mode(size, pygame.RESIZABLE)
                self.app.update(0.01)
                original_clip = self.app.viewport.canvas.get_clip()
                self.app.draw()
                self.assertEqual(original_clip, self.app.viewport.canvas.get_clip())
            self.key(pygame.K_RETURN)
            self.app.update(2)
            self.app.draw()


if __name__ == "__main__":
    unittest.main()
