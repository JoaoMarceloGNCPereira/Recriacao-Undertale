"""Trajetória até a parede, perseguição por distância e botões F3 escalados."""

import os
import random
import sys
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame
from battle.defense.knight import EmbeddedSwords
from battle.defense.skeleton import SeekingEnergy, BoneTunnel
from battle.defense.geometry import Projectile
from battle.defense.heart import Heart
from battle.controller import BattleState
from game import GameApp


class DefenseAdjustmentTests(unittest.TestCase):
    arena = pygame.Rect(110, 214, 420, 158)

    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_sword_travels_to_opposite_wall_then_stays_embedded(self):
        pattern = EmbeddedSwords(self.arena, random.Random(2))
        heart = Heart(self.arena)
        pattern.update(0.2, heart)
        sword = pattern.swords[0]
        path = sword.destination - sword.origin
        self.assertFalse(pattern.segments[0].active)
        for axis, span in ((0, self.arena.width), (1, self.arena.height)):
            if abs(path[axis]) == span:
                break
        else:
            self.fail("A trajetória deve terminar na borda oposta.")
        flight_time = path.length() / pattern.flight_speed
        pattern.update(pattern.warning_duration + flight_time / 2, heart)
        self.assertLess(
            pattern.segments[0].end.distance_to(sword.origin + path / 2), 0.001
        )
        self.assertTrue(pattern.segments[0].active)
        pattern.update(flight_time, heart)
        self.assertLess(pattern.segments[0].end.distance_to(sword.destination), 0.001)
        tail = pattern.segments[0].start.copy()
        pattern.update(1, heart)
        self.assertEqual(pattern.segments[0].start, tail)
        self.assertLess(pattern.segments[0].end.distance_to(sword.destination), 0.001)
        self.assertAlmostEqual(tail.distance_to(sword.destination), sword.length)

    def test_energy_accelerates_more_at_distance_without_exceeding_limit(self):
        velocities = []
        for distance in (20, 250):
            pattern = SeekingEnergy(self.arena, random.Random(1))
            pattern.spawned = 4
            projectile = Projectile((150, 280), (0, 0))
            pattern.projectiles = [projectile]
            heart = Heart(self.arena)
            heart.position.update(150 + distance, 280)
            pattern.step(0.1, heart)
            velocities.append(projectile.velocity.length())
        self.assertGreater(velocities[1], velocities[0] * 2)
        self.assertLessEqual(velocities[1], SeekingEnergy.far_speed)

    def test_bones_use_new_speed(self):
        pattern = BoneTunnel(self.arena, random.Random(1))
        heart = Heart(self.arena)
        pattern.update(0.21, heart)
        before = pattern.gates[0][0]
        pattern.update(0.2, heart)
        self.assertAlmostEqual(abs(pattern.gates[0][0] - before), 155 * 0.2)

    def test_f3_buttons_launch_all_patterns_with_scaled_clicks_and_reset_hp(self):
        app = GameApp((1280, 720), start_scene="battle")
        for rect, label, enemy, pattern in app.attack_launcher.buttons:
            app.controller.player.current_hp = 1
            app.process_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F3))
            self.assertTrue(app.inspector.enabled)
            app.draw()
            viewport = app.viewport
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
            app.process_event(
                pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position)
            )
            self.assertFalse(app.inspector.enabled)
            self.assertEqual(app.controller.state, BattleState.ENEMY_ATTACK)
            self.assertEqual(app.controller.enemy_theme, enemy)
            self.assertIsInstance(app.battle_screen.defense_view.round.pattern, pattern)
            self.assertEqual(
                app.controller.player.current_hp, app.controller.player.max_hp
            )
            app.update(0.1)
            self.assertGreater(app.battle_screen.defense_view.round.elapsed, 0)

    def test_test_buttons_do_nothing_outside_f3_or_on_title(self):
        app = GameApp(start_scene="battle")
        rect, _, _, _ = app.attack_launcher.buttons[0]
        position = (round(rect.centerx * 1.5), round(rect.centery * 1.5))
        app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position)
        )
        self.assertEqual(app.controller.state, BattleState.PLAYER_MENU)
        app.show_scene("title")
        app.process_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F3))
        app.process_event(
            pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=position)
        )
        self.assertEqual(app.scene, "title")
