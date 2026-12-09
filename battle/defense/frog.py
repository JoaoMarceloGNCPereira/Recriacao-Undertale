"""Sapo: saltos com gravidade, chuva e língua com aviso antes da estocada."""

import pygame
from battle.defense.pattern import DefensePattern
from battle.defense.geometry import Projectile, GREEN, BLUE, WARNING
from ui.enemy_sprite import EnemySprite


class JumpingFrog(DefensePattern):
    """Sapo com gravidade, rebote nas paredes e salto sorteado ao tocar o chão."""

    name = "SAPO SALTITANTE"
    gravity_enabled = True
    radius = 16

    def __init__(self, arena, random_source):
        super().__init__(arena, random_source)
        self.position = pygame.Vector2(arena.left + 25, arena.bottom - self.radius)
        self.sprite = EnemySprite("frog")
        self.velocity = pygame.Vector2(self.random.choice((-125, 125)), -240)

    def step(self, dt, heart):
        """Produz movimento e obstáculos do padrão neste instante, sem alterar HP."""
        self.velocity.y += 650 * dt
        self.position += self.velocity * dt
        if (
            self.position.x < self.arena.left + self.radius
            or self.position.x > self.arena.right - self.radius
        ):
            self.position.x = max(
                self.arena.left + self.radius,
                min(self.arena.right - self.radius, self.position.x),
            )
            self.velocity.x *= -1
        if self.position.y >= self.arena.bottom - self.radius:
            self.position.y = self.arena.bottom - self.radius
            self.velocity.update(
                self.random.choice((-1, 1)) * self.random.uniform(100, 175),
                -self.random.uniform(235, 310),
            )

    def collides(self, heart):
        """Testa contato com obstáculos ativos, ignorando avisos sem dano."""
        return heart.position.distance_to(self.position) <= heart.radius + self.radius

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        if self.sprite.image is not None:
            frame = pygame.Rect(0, 0, self.radius * 2, self.radius * 2)
            frame.center = self.position
            self.sprite.draw(surface, frame)
            return
        pygame.draw.circle(surface, GREEN, self.position, self.radius)
        for offset in (-7, 7):
            pygame.draw.circle(
                surface, (255, 255, 255), self.position + (offset, -9), 4
            )


class FrogRain(DefensePattern):
    """Gotas em posições e intervalos sorteados, aceleradas pela gravidade."""

    name = "CHUVA"

    def __init__(self, arena, random_source):
        super().__init__(arena, random_source)
        self.next_drop = 0.2

    def step(self, dt, heart):
        """Produz movimento e obstáculos do padrão neste instante, sem alterar HP."""
        if self.elapsed >= self.next_drop:
            self.next_drop = self.elapsed + self.random.uniform(0.16, 0.26)
            x = self.random.uniform(self.arena.left + 8, self.arena.right - 8)
            self.projectiles.append(
                Projectile((x, self.arena.top - 8), (0, 30), 4, BLUE, (0, 155))
            )


class FrogTongue(DefensePattern):
    """Persegue a altura, trava a mira, avisa e executa a estocada."""

    name = "LINGUA RELAMPAGO"
    duration = 8.5

    def __init__(self, arena, random_source):
        super().__init__(arena, random_source)
        self.left_side = self.random.choice((True, False))
        self.sprite = EnemySprite("frog")
        self.position = pygame.Vector2(
            arena.left + 16 if self.left_side else arena.right - 16, arena.centery
        )
        self.phase = "tracking"
        self.phase_time = 0

    def step(self, dt, heart):
        """Produz movimento e obstáculos do padrão neste instante, sem alterar HP."""
        self.phase_time += dt
        if self.phase == "tracking":
            self.position.y += max(
                -95 * dt, min(95 * dt, heart.position.y - self.position.y)
            )
            if self.phase_time >= 0.9:
                self.phase, self.phase_time = "warning", 0
        elif self.phase == "warning" and self.phase_time >= 0.55:
            self.phase, self.phase_time = "strike", 0
        elif self.phase == "strike" and self.phase_time >= 0.22:
            self.phase, self.phase_time = "retract", 0
        elif self.phase == "retract" and self.phase_time >= 0.3:
            self.phase, self.phase_time = "tracking", 0
        far_x = self.arena.right if self.left_side else self.arena.left
        if self.phase == "warning":
            self.segment(self.position, (far_x, self.position.y), 1, WARNING, False)
        elif self.phase in ("strike", "retract"):
            fraction = (
                min(1, self.phase_time / 0.07)
                if self.phase == "strike"
                else max(0, 1 - self.phase_time / 0.3)
            )
            end = self.position + pygame.Vector2(
                (far_x - self.position.x) * fraction, 0
            )
            self.segment(self.position, end, 7, (255, 70, 100))

    def collides(self, heart):
        """Testa contato com obstáculos ativos, ignorando avisos sem dano."""
        return (
            super().collides(heart)
            or heart.position.distance_to(self.position) <= 16 + heart.radius
        )

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        super().draw(surface)
        if self.sprite.image is None:
            pygame.draw.circle(surface, GREEN, self.position, 16)
        else:
            frame = pygame.Rect(0, 0, 32, 32)
            frame.center = self.position
            self.sprite.draw(surface, frame)
