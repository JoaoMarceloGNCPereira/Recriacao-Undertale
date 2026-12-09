"""Defesa determinística: dez padrões, avisos, gravidade, turnos e derrota."""

import os
import random
import sys
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pygame
from battle.defense.round import DefenseRound, PATTERNS
from battle.defense.heart import Heart
from battle.defense.frog import FrogTongue, JumpingFrog
from battle.defense.skeleton import MagicBeams, StaffBarrage, SeekingEnergy
from battle.defense.knight import EmbeddedSwords
from battle.defense.geometry import touches_segment
from battle.controller import BattleController, BattleState
from game import GameApp


class DefenseTests(unittest.TestCase):
    arena = pygame.Rect(110, 214, 420, 158)

    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_all_ten_patterns_finish_draw_and_have_bounded_objects(self):
        self.assertEqual(sum(map(len, PATTERNS.values())), 10)
        surface = pygame.Surface((640, 480))
        for enemy, patterns in PATTERNS.items():
            for pattern in patterns:
                with self.subTest(pattern=pattern.__name__):
                    session = DefenseRound(
                        self.arena,
                        enemy,
                        random_source=random.Random(7),
                        pattern_class=pattern,
                    )
                    contacts = []
                    for _ in range(660):
                        session.update(
                            1 / 60, lambda damage: contacts.append(damage) or True
                        )
                        session.pattern.draw(surface)
                        session.heart.draw(surface)
                    self.assertTrue(session.finished)
                    self.assertLessEqual(len(contacts), 11)
                    self.assertLess(len(session.pattern.projectiles), 70)

    def test_choice_avoids_immediate_repeat_and_seed_reproduces(self):
        for enemy, patterns in PATTERNS.items():
            for previous in patterns:
                session = DefenseRound(
                    self.arena, enemy, previous.__name__, random.Random(9)
                )
                self.assertNotEqual(type(session.pattern), previous)
        a = DefenseRound(self.arena, "frog", random_source=random.Random(2))
        b = DefenseRound(self.arena, "frog", random_source=random.Random(2))
        self.assertEqual(type(a.pattern), type(b.pattern))

    def test_gravity_only_for_frog_jump_and_jump_requires_floor(self):
        for enemy, patterns in PATTERNS.items():
            for pattern in patterns:
                session = DefenseRound(self.arena, enemy, pattern_class=pattern)
                self.assertEqual(session.heart.gravity_enabled, pattern is JumpingFrog)
        heart = Heart(self.arena, True)
        heart.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
        heart.update(0.1)
        self.assertLess(heart.position.y, self.arena.bottom - heart.radius)
        speed = heart.vertical_speed
        heart.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
        self.assertEqual(heart.vertical_speed, speed)

    def test_free_movement_bounds_and_diagonal_speed(self):
        heart = Heart(self.arena)
        initial = heart.position.copy()
        heart.keys = {pygame.K_RIGHT, pygame.K_DOWN}
        heart.update(0.1)
        self.assertAlmostEqual(heart.position.distance_to(initial), heart.speed * 0.1)
        heart.update(100)
        self.assertTrue(self.arena.collidepoint(heart.position))

    def test_segment_collision_uses_line_not_entire_bounding_box(self):
        self.assertFalse(
            touches_segment(
                pygame.Vector2(0, 100),
                5,
                pygame.Vector2(0, 0),
                pygame.Vector2(100, 100),
                5,
            )
        )
        self.assertTrue(
            touches_segment(
                pygame.Vector2(50, 50),
                5,
                pygame.Vector2(0, 0),
                pygame.Vector2(100, 100),
                5,
            )
        )

    def test_beam_warning_does_not_damage_and_active_beam_does(self):
        pattern = MagicBeams(self.arena, random.Random(3))
        heart = Heart(self.arena)
        pattern.update(0.21, heart)
        self.assertTrue(pattern.segments)
        self.assertTrue(all(not segment.active for segment in pattern.segments))
        heart.position = pattern.segments[0].start.lerp(pattern.segments[0].end, 0.5)
        self.assertFalse(pattern.collides(heart))
        pattern.update(0.86, heart)
        self.assertTrue(pattern.collides(heart))

    def test_every_beam_wave_has_at_least_two_separated_beams(self):
        for seed in range(30):
            pattern = MagicBeams(self.arena, random.Random(seed))
            heart = Heart(self.arena)
            for _ in range(5):
                pattern.update(2.1, heart)
                self.assertIn(len(pattern.beams), (2, 3))
                for index, (start, end, _) in enumerate(pattern.beams):
                    for other_start, other_end, _ in pattern.beams[index + 1 :]:
                        vertical = start[0] == end[0]
                        other_vertical = other_start[0] == other_end[0]
                        if vertical == other_vertical:
                            axis = 0 if vertical else 1
                            self.assertGreater(abs(start[axis] - other_start[axis]), 34)

    def test_tongue_locks_height_during_warning_and_strike(self):
        pattern = FrogTongue(self.arena, random.Random(1))
        heart = Heart(self.arena)
        pattern.update(0.95, heart)
        y = pattern.position.y
        heart.position.y += 30
        pattern.update(0.3, heart)
        self.assertEqual(pattern.position.y, y)
        self.assertFalse(any(segment.active for segment in pattern.segments))

    def test_knight_embedded_swords_persist_and_staff_fires_fifteen(self):
        session = DefenseRound(
            self.arena,
            "knight",
            pattern_class=EmbeddedSwords,
            random_source=random.Random(2),
        )
        session.update(8, lambda damage: True)
        self.assertIn(len(session.pattern.swords), (6, 7))
        self.assertTrue(
            all(95 <= sword.length <= 135 for sword in session.pattern.swords)
        )
        self.assertTrue(all(segment.active for segment in session.pattern.segments))
        pattern = StaffBarrage(self.arena, random.Random(1))
        heart = Heart(self.arena)
        pattern.update(1.2, heart)
        self.assertEqual(len(pattern.projectiles), 5)
        for _ in range(2):
            pattern.update(2.1, heart)
        self.assertEqual(pattern.shots, 3)

    def test_seeking_energy_adds_fourth_and_keeps_translucent_trails(self):
        pattern = SeekingEnergy(self.arena, random.Random(1))
        heart = Heart(self.arena)
        for _ in range(600):
            pattern.update(1 / 120, heart)
        self.assertEqual(pattern.spawned, 4)
        self.assertTrue(all(p.has_trail for p in pattern.projectiles))
        self.assertTrue(all(len(p.trail) <= 32 for p in pattern.projectiles))

    def test_invulnerability_prevents_damage_every_frame(self):
        session = DefenseRound(self.arena, "frog")
        session.pattern.collides = lambda heart: True
        contacts = []
        session.update(3, lambda damage: contacts.append(damage) or True)
        self.assertEqual(len(contacts), 3)

    def test_damage_defense_and_defeat_cannot_be_cancelled(self):
        controller = BattleController()
        controller.select_action("ITEM")
        controller.use_inventory_item(1)  # Força: usar poção marca o turno.
        controller.return_to_menu()
        self.assertEqual(controller.state, BattleState.ENEMY_ATTACK)
        controller.finish_defense()
        self.assertEqual(controller.state, BattleState.PLAYER_MENU)
        controller.select_action("ACT")
        controller.act_turn_spent = True
        controller.finish_act_reading()  # Resposta sem rendição custa uma defesa.
        self.assertEqual(controller.state, BattleState.ENEMY_ATTACK)
        controller.player.defense_bonus = 50
        self.assertTrue(controller.receive_enemy_hit(3))
        self.assertEqual(controller.player.current_hp, 19)
        controller.return_to_menu()
        self.assertEqual(controller.state, BattleState.ENEMY_ATTACK)
        controller.player.current_hp = 1
        self.assertFalse(controller.receive_enemy_hit(3))
        self.assertEqual(controller.state, BattleState.DEFEAT)
        controller.finish_defense()
        controller.select_action("FIGHT")
        self.assertEqual(controller.state, BattleState.DEFEAT)

    def test_ui_pause_inspector_and_defeat_exit(self):
        app = GameApp(start_scene="battle")
        app.controller.start_defense()
        app.battle_screen._refresh_dialogue()
        app.process_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F3))
        app.update(5)
        self.assertEqual(app.battle_screen.defense_view.round.elapsed, 0)
        app.draw()
        self.assertTrue(
            any(region["name"] == "Heart" for region in app.inspector.regions)
        )
        for size in ((640, 480), (1280, 720), (800, 900)):
            app.window = pygame.display.set_mode(size, pygame.RESIZABLE)
            clip = app.viewport.canvas.get_clip()
            app.draw()
            self.assertEqual(app.viewport.canvas.get_clip(), clip)
        app.process_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F3))
        app.controller.player.current_hp = 1
        app.controller.receive_enemy_hit(3)
        app.battle_screen._refresh_dialogue()
        app.draw()
        app.process_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        self.assertEqual(app.scene, "enemies")
