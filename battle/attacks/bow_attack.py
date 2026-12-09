"""Arco: alvo e desvio escolhem destinos, em vez de tremer a cada frame."""

import random

import pygame

from battle.attacks.base import PlayerAttack, WHITE, RED, precision


class BowAttack(PlayerAttack):
    """Mira por teclado com oscilação suave; o ponto desenhado determina o acerto."""

    title = "ARCO"
    controls = "SETAS / WASD: MIRAR | ENTER / ESPACO: DISPARAR"
    radius = 25
    movement_speed = 185
    target_speed = 85
    drift_range = (28, 20)

    def __init__(self, rect, random_source=None):
        super().__init__(rect)
        self.random = random_source or random.Random()
        self.target = pygame.Vector2(self.rect.center)
        self.destination = self.target.copy()
        self.drift = pygame.Vector2()
        self.drift_destination = pygame.Vector2()
        self.next_destination_time = 0
        self.aim_position = pygame.Vector2(self.rect.centerx + 100, self.rect.centery)
        self.aim = self.aim_position.copy()
        self.impact = None

    def update_aim(self):
        """A posição controlada pelas teclas recebe uma oscilação suave e visível."""
        point = self.aim_position + self.drift
        self.aim = pygame.Vector2(
            max(self.rect.left, min(self.rect.right - 1, point.x)),
            max(self.rect.top, min(self.rect.bottom - 1, point.y)),
        )

    def fire(self):
        """Confirma a tentativa uma vez; a arma resolve agora ou após o voo."""
        if self.fired:
            return
        self.update_aim()
        self.fired = True
        self.impact = self.aim.copy()
        self.finish(precision(self.impact.distance_to(self.target), self.radius))

    def update_motion(self, dt):
        """Atualiza posições e acertos da arma no subpasso atual."""
        if self.elapsed >= self.next_destination_time:
            margin = self.radius + 4
            self.destination = pygame.Vector2(
                self.random.uniform(self.rect.left + margin, self.rect.right - margin),
                self.random.uniform(self.rect.top + margin, self.rect.bottom - margin),
            )
            self.drift_destination = pygame.Vector2(
                self.random.uniform(-self.drift_range[0], self.drift_range[0]),
                self.random.uniform(-self.drift_range[1], self.drift_range[1]),
            )
            self.next_destination_time = self.elapsed + 0.45
        direction = self.destination - self.target
        if direction.length() > 0:
            self.target += direction.normalize() * min(
                self.target_speed * dt, direction.length()
            )
        self.drift += (self.drift_destination - self.drift) * min(1, 5 * dt)
        left = bool(self.held_keys & {pygame.K_LEFT, pygame.K_a})
        right = bool(self.held_keys & {pygame.K_RIGHT, pygame.K_d})
        up = bool(self.held_keys & {pygame.K_UP, pygame.K_w})
        down = bool(self.held_keys & {pygame.K_DOWN, pygame.K_s})
        direction = pygame.Vector2(right - left, down - up)
        if direction.length_squared() > 0:
            self.aim_position += direction.normalize() * self.movement_speed * dt
        self.aim_position.x = max(
            self.rect.left, min(self.rect.right - 1, self.aim_position.x)
        )
        self.aim_position.y = max(
            self.rect.top, min(self.rect.bottom - 1, self.aim_position.y)
        )
        self.update_aim()

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        for radius in (self.radius, 17, 9):
            pygame.draw.circle(surface, WHITE, self.target, radius, 2)
        pygame.draw.circle(surface, RED, self.target, 3)
        point = self.impact if self.impact is not None else self.aim
        if point is not None:
            x, y = round(point.x), round(point.y)
            pygame.draw.circle(surface, RED, (x, y), 7, 1)
            pygame.draw.line(surface, WHITE, (x - 13, y), (x + 13, y), 1)
            pygame.draw.line(surface, WHITE, (x, y - 13), (x, y + 13), 1)

    def debug_regions(self):
        """Expõe nomes, retângulos e dados simples para a inspeção F3."""
        return super().debug_regions() + [
            (
                "Bow aim",
                (self.aim.x - 13, self.aim.y - 13, 26, 26),
                {
                    "position": tuple(round(value, 2) for value in self.aim),
                    "movement_speed": self.movement_speed,
                },
            ),
            (
                "Bow target",
                (
                    self.target.x - self.radius,
                    self.target.y - self.radius,
                    self.radius * 2,
                    self.radius * 2,
                ),
                {
                    "radius": self.radius,
                    "drift": tuple(round(v, 2) for v in self.drift),
                },
            ),
        ]
