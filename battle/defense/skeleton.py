"""Arquimago: corredor de ossos, rajadas, feixes e energia perseguidora."""

import pygame
from battle.defense.pattern import DefensePattern
from battle.defense.geometry import Projectile, BLUE, WHITE, WARNING


class BoneTunnel(DefensePattern):
    """Pares de ossos móveis delimitam aberturas com variação limitada."""

    name = "CORREDOR DE OSSOS"
    duration = 9
    movement_speed = 155
    gate_interval = 0.9

    def __init__(self, arena, random_source):
        super().__init__(arena, random_source)
        self.direction = self.random.choice((-1, 1))
        self.gates = []
        self.next_gate = 0.2
        self.gap_center = arena.centery

    def step(self, dt, heart):
        """Produz movimento e obstáculos do padrão neste instante, sem alterar HP."""
        if self.elapsed >= self.next_gate:
            self.next_gate = self.elapsed + self.gate_interval
            self.gap_center += self.random.uniform(-28, 28)
            self.gap_center = max(
                self.arena.top + 55, min(self.arena.bottom - 55, self.gap_center)
            )
            x = self.arena.left - 12 if self.direction == 1 else self.arena.right + 12
            self.gates.append([x, self.gap_center])
        for gate in self.gates:
            gate[0] += self.direction * self.movement_speed * dt
            self.segment((gate[0], self.arena.top), (gate[0], gate[1] - 39), 8)
            self.segment((gate[0], gate[1] + 39), (gate[0], self.arena.bottom), 8)
        self.gates = [
            gate
            for gate in self.gates
            if self.arena.left - 25 < gate[0] < self.arena.right + 25
        ]

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        super().draw(surface)
        for segment in self.segments:
            for point in (segment.start, segment.end):
                pygame.draw.circle(surface, WHITE, point + (-3, 0), 4)
                pygame.draw.circle(surface, WHITE, point + (3, 0), 4)


class StaffBarrage(DefensePattern):
    """Cajado seguidor que executa exatamente três rajadas de cinco tiros."""

    name = "CAJADO DO ARQUIMAGO"
    duration = 8.5

    def __init__(self, arena, random_source):
        super().__init__(arena, random_source)
        self.staff_x = float(arena.centerx)
        self.shots = 0
        self.next_shot = 1.1
        self.offset = self.random.uniform(-20, 20)

    def step(self, dt, heart):
        """Produz movimento e obstáculos do padrão neste instante, sem alterar HP."""
        if self.shots < 3:
            self.staff_x += max(
                -85 * dt, min(85 * dt, heart.position.x + self.offset - self.staff_x)
            )
            self.staff_x = max(
                self.arena.left + 15, min(self.arena.right - 15, self.staff_x)
            )
            if self.elapsed >= self.next_shot:
                for angle in (-56, -28, 0, 28, 56):
                    velocity = pygame.Vector2(0, -100).rotate(angle)
                    self.projectiles.append(
                        Projectile(
                            (self.staff_x, self.arena.bottom - 12), velocity, 5, BLUE
                        )
                    )
                self.shots += 1
                self.next_shot = self.elapsed + self.random.uniform(1.7, 2.0)
                self.offset = self.random.uniform(-20, 20)

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        super().draw(surface)
        x = round(self.staff_x)
        pygame.draw.line(
            surface, WHITE, (x, self.arena.bottom), (x, self.arena.bottom - 15), 3
        )
        pygame.draw.circle(surface, BLUE, (x, self.arena.bottom - 17), 6, 2)
        if self.shots < 3 and self.next_shot - self.elapsed < 0.55:
            pygame.draw.circle(surface, WARNING, (x, self.arena.bottom - 17), 9, 1)


class MagicBeams(DefensePattern):
    """Ondas de dois ou três feixes, com aviso visual antes do dano."""

    name = "FEIXES ARCANOS"
    duration = 9

    def __init__(self, arena, random_source):
        super().__init__(arena, random_source)
        self.next_wave = 0.2
        self.beams = []

    def step(self, dt, heart):
        """Produz movimento e obstáculos do padrão neste instante, sem alterar HP."""
        if self.elapsed >= self.next_wave:
            self.next_wave = self.elapsed + 2.0
            self._spawn_wave()
        for start, end, born in self.beams:
            age = self.elapsed - born
            if age < 0.85:
                self.segment(start, end, 2, WARNING, False)
            elif age < 1.3:
                self.segment(start, end, 24, BLUE)

    def _spawn_wave(self):
        """Sorteia orientações e faixas distintas para a próxima onda de feixes."""
        self.beams.clear()
        # Dois ou três por onda; faixas distintas evitam feixes sobrepostos.
        vertical_count, horizontal_count = self.random.choice(
            ((2, 0), (0, 2), (1, 1), (2, 1), (1, 2))
        )
        for vertical, count, lanes in (
            (True, vertical_count, 4),
            (False, horizontal_count, 3),
        ):
            for lane in self.random.sample(range(lanes), count):
                fraction = (lane + self.random.uniform(0.4, 0.6)) / lanes
                if vertical:
                    coordinate = self.arena.left + self.arena.width * fraction
                    start, end = (coordinate, self.arena.top), (
                        coordinate,
                        self.arena.bottom,
                    )
                else:
                    coordinate = self.arena.top + self.arena.height * fraction
                    start, end = (self.arena.left, coordinate), (
                        self.arena.right,
                        coordinate,
                    )
                self.beams.append((start, end, self.elapsed))


class SeekingEnergy(DefensePattern):
    """Direção suavizada e velocidade desejada maior quando distante do coração."""

    name = "ENERGIA PERSEGUIDORA"
    duration = 9
    near_speed = 70
    far_speed = 190
    distance_for_full_speed = 260
    steering_speed = 2.8

    def __init__(self, arena, random_source):
        super().__init__(arena, random_source)
        self.spawned = 0

    def step(self, dt, heart):
        """Produz movimento e obstáculos do padrão neste instante, sem alterar HP."""
        desired = 3 if self.elapsed < 4.5 else 4
        while self.spawned < desired:
            x = self.arena.left + (self.spawned + 1) * self.arena.width / 5
            x += self.random.uniform(-12, 12)
            if self.spawned == 3:
                # Não materializa o reforço diretamente sobre o coração.
                candidates = [
                    pygame.Vector2(self.arena.left + 15, self.arena.top + 10),
                    pygame.Vector2(self.arena.right - 15, self.arena.top + 10),
                ]
                x = max(
                    candidates, key=lambda point: point.distance_to(heart.position)
                ).x
            self.projectiles.append(
                Projectile(
                    (x, self.arena.top + 7),
                    (self.random.uniform(-15, 15), 30),
                    6,
                    BLUE,
                    trail=True,
                )
            )
            self.spawned += 1
        for projectile in self.projectiles:
            direction = heart.position - projectile.position
            if direction.length_squared():
                fraction = min(1, direction.length() / self.distance_for_full_speed)
                speed = self.near_speed + (self.far_speed - self.near_speed) * fraction
                desired_velocity = direction.normalize() * speed
                projectile.velocity += (desired_velocity - projectile.velocity) * min(
                    1, dt * self.steering_speed
                )
