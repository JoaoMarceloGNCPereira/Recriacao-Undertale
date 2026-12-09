"""Cavaleiro: espadas horizontais, balanços móveis e estocadas persistentes."""

import math
import pygame
from battle.defense.pattern import DefensePattern
from battle.defense.geometry import WHITE, WARNING, draw_sword


class SwordVolley(DefensePattern):
    name = "RAJADA DE ESPADAS"

    def __init__(self, arena, random_source):
        super().__init__(arena, random_source)
        self.swords = []
        self.next_wave = 0

    def step(self, dt, heart):
        if self.elapsed >= self.next_wave:
            self.next_wave = self.elapsed + 2.3
            # Uma faixa vazia garante uma passagem em cada onda.
            lanes = list(range(6))
            self.random.shuffle(lanes)
            for lane in lanes[: self.random.choice((3, 4))]:
                y = self.arena.top + (lane + 0.5) * self.arena.height / 6
                self.swords.append([self.arena.left - self.random.uniform(40, 100), y])
        for sword in self.swords:
            sword[0] += 145 * dt
            self.segment((sword[0] - 42, sword[1]), sword, 4)
        self.swords = [
            sword for sword in self.swords if sword[0] < self.arena.right + 50
        ]

    def draw(self, surface):
        for segment in self.segments:
            draw_sword(surface, segment.start, segment.end)


class SwingingSwords(DefensePattern):
    name = "LAMINAS GIRATORIAS"

    def __init__(self, arena, random_source):
        super().__init__(arena, random_source)
        self.phase = self.random.uniform(0, math.tau)

    def step(self, dt, heart):
        for side in (-1, 1):
            x = self.arena.left + 12 if side == -1 else self.arena.right - 12
            y = (
                self.arena.centery
                + math.sin(self.elapsed * 0.7 + self.phase)
                * (self.arena.height / 2 - 22)
                * side
            )
            angle = math.sin(self.elapsed * 1.5 + self.phase) * 65
            direction = pygame.Vector2(-side, 0).rotate(angle)
            pivot = pygame.Vector2(x, y)
            self.segment(pivot, pivot + direction * 205, 5)

    def draw(self, surface):
        for segment in self.segments:
            draw_sword(surface, segment.start, segment.end)


class EmbeddedSwords(DefensePattern):
    name = "ESPADAS FINCADAS"

    def __init__(self, arena, random_source):
        super().__init__(arena, random_source)
        self.swords = []
        self.next_sword = 0.2
        self.total = self.random.choice((3, 4))

    def step(self, dt, heart):
        if len(self.swords) < self.total and self.elapsed >= self.next_sword:
            self.next_sword = self.elapsed + 1.7
            side = self.random.choice(("left", "right", "top", "bottom"))
            if side in ("left", "right"):
                origin = pygame.Vector2(
                    self.arena.left if side == "left" else self.arena.right,
                    self.random.uniform(self.arena.top + 20, self.arena.bottom - 20),
                )
                direction = pygame.Vector2(1 if side == "left" else -1, 0)
            else:
                origin = pygame.Vector2(
                    self.random.uniform(self.arena.left + 20, self.arena.right - 20),
                    self.arena.top if side == "top" else self.arena.bottom,
                )
                direction = pygame.Vector2(0, 1 if side == "top" else -1)
            direction = direction.rotate(self.random.uniform(-30, 30))
            self.swords.append(
                (origin, direction, self.elapsed, self.random.uniform(55, 90))
            )
        for origin, direction, born, length in self.swords:
            age = self.elapsed - born
            warning = age < 0.7
            extension = length if warning else length * min(1, (age - 0.7) / 0.16)
            self.segment(
                origin,
                origin + direction * extension,
                1 if warning else 5,
                WARNING if warning else WHITE,
                not warning,
            )

    def draw(self, surface):
        for segment in self.segments:
            if segment.active:
                draw_sword(surface, segment.start, segment.end)
            else:
                segment.draw(surface)
