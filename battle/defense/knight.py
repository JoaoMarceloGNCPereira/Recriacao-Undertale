"""Cavaleiro: espadas horizontais, balanços móveis e estocadas persistentes."""

import math
from dataclasses import dataclass
import pygame
from battle.defense.pattern import DefensePattern
from battle.defense.geometry import WHITE, WARNING, draw_sword


class SwordVolley(DefensePattern):
    """Espadas percorrem faixas sorteadas, deixando passagens livres."""

    name = "RAJADA DE ESPADAS"

    def __init__(self, arena, random_source):
        super().__init__(arena, random_source)
        self.swords = []
        self.next_wave = 0

    def step(self, dt, heart):
        """Produz movimento e obstáculos do padrão neste instante, sem alterar HP."""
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
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        for segment in self.segments:
            draw_sword(surface, segment.start, segment.end)


class SwingingSwords(DefensePattern):
    """Lâminas oscilantes em pivôs laterais que também sobem e descem."""

    name = "LAMINAS GIRATORIAS"

    def __init__(self, arena, random_source):
        super().__init__(arena, random_source)
        self.phase = self.random.uniform(0, math.tau)

    def step(self, dt, heart):
        """Produz movimento e obstáculos do padrão neste instante, sem alterar HP."""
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
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        for segment in self.segments:
            draw_sword(surface, segment.start, segment.end)


@dataclass
class TravelingSword:
    """Trajeto fixo. A ponta para na parede de destino e o corpo fica na arena."""

    origin: pygame.Vector2
    destination: pygame.Vector2
    born: float
    length: float


class EmbeddedSwords(DefensePattern):
    """Espadas atravessam a arena e param na parede oposta até o fim da fase."""

    name = "ESPADAS FINCADAS"
    duration = 9
    warning_duration = 0.7
    flight_speed = 360
    spawn_interval = 0.95
    length_range = (95, 135)

    def __init__(self, arena, random_source):
        super().__init__(arena, random_source)
        self.swords = []
        self.next_sword = 0.2
        self.total = self.random.choice((6, 7))

    def step(self, dt, heart):
        """Produz movimento e obstáculos do padrão neste instante, sem alterar HP."""
        if len(self.swords) < self.total and self.elapsed >= self.next_sword:
            self.next_sword = self.elapsed + self.spawn_interval
            self._spawn_sword()
        for sword in self.swords:
            age = self.elapsed - sword.born
            if age < self.warning_duration:
                self.segment(sword.origin, sword.destination, 1, WARNING, False)
                continue
            path = sword.destination - sword.origin
            direction = path.normalize()
            # Ao alcançar a próxima parede, a distância para de crescer.
            distance = min(
                path.length(), (age - self.warning_duration) * self.flight_speed
            )
            tip = sword.origin + direction * distance
            tail = tip - direction * sword.length
            self.segment(tail, tip, 5, WHITE)

    def _spawn_sword(self):
        """Sorteia origem, parede oposta e tamanho; mantém fixa a trajetória da nova espada."""
        side = self.random.choice(("left", "right", "top", "bottom"))
        if side in ("left", "right"):
            origin = pygame.Vector2(
                self.arena.left if side == "left" else self.arena.right,
                self.random.uniform(self.arena.top + 20, self.arena.bottom - 20),
            )
            destination = pygame.Vector2(
                self.arena.right if side == "left" else self.arena.left,
                self.random.uniform(self.arena.top + 15, self.arena.bottom - 15),
            )
        else:
            origin = pygame.Vector2(
                self.random.uniform(self.arena.left + 20, self.arena.right - 20),
                self.arena.top if side == "top" else self.arena.bottom,
            )
            destination = pygame.Vector2(
                self.random.uniform(self.arena.left + 15, self.arena.right - 15),
                self.arena.bottom if side == "top" else self.arena.top,
            )
        self.swords.append(
            TravelingSword(
                origin,
                destination,
                self.elapsed,
                self.random.uniform(*self.length_range),
            )
        )

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        for segment in self.segments:
            if segment.active:
                draw_sword(surface, segment.start, segment.end)
            else:
                segment.draw(surface)
