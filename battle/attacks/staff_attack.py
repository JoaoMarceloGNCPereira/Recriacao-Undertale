"""Cajado: três projéteis, cinco alvos horizontais e pontuação somada."""

from dataclasses import dataclass

import pygame

from battle.attacks.base import (
    PlayerAttack,
    WHITE,
    BLUE,
    RED,
    precision,
    reflected_position,
)


@dataclass
class MagicTarget:
    """Posição, tamanho e deslocamento horizontal de um alvo do cajado."""

    x: float
    y: float
    radius: float
    start_x: float
    speed: float
    flash_time: float = 0


@dataclass
class MagicProjectile:
    """Posição, velocidade e resultado individual de um tiro do cajado."""

    position: pygame.Vector2
    velocity: pygame.Vector2
    score: float = 0
    finished: bool = False
    target_index: int | None = None


class StaffAttack(PlayerAttack):
    """Três tiros independentes em cinco alvos, com bônus por alvos diferentes."""

    title = "CAJADO"
    controls = "A/D OU ESQUERDA/DIREITA: MOVER | ENTER: DISPARAR"
    shot_count = 3
    movement_speed = 180
    projectile_speed = 155
    spread_speed = 40

    def __init__(self, rect):
        super().__init__(rect)
        self.staff_x = float(self.rect.centerx)
        self.projectiles = []
        self.targets = []
        for index in range(5):
            radius = 15 + (4 - index) * 6
            x = self.rect.left + self.rect.width * (index + 1) / 6
            self.targets.append(
                MagicTarget(
                    x,
                    self.rect.top + 8 + index * 17,
                    radius,
                    x,
                    (55 + index * 9) * (-1 if index % 2 else 1),
                )
            )

    def fire(self):
        """Confirma a tentativa uma vez; a arma resolve agora ou após o voo."""
        if self.fired:
            return
        self.fired = True
        origin = pygame.Vector2(self.staff_x, self.rect.bottom - 25)
        self.projectiles = [
            MagicProjectile(
                origin.copy(), pygame.Vector2(horizontal, -self.projectile_speed)
            )
            for horizontal in (-self.spread_speed, 0, self.spread_speed)
        ]

    def update_motion(self, dt):
        """Atualiza posições e acertos da arma no subpasso atual."""
        for target in self.targets:
            target.x = reflected_position(
                target.start_x,
                target.speed,
                self.elapsed,
                self.rect.left + target.radius,
                self.rect.right - target.radius,
            )
            target.flash_time = max(0, target.flash_time - dt)
        if not self.fired:
            left = bool(self.held_keys & {pygame.K_a, pygame.K_LEFT})
            right = bool(self.held_keys & {pygame.K_d, pygame.K_RIGHT})
            self.staff_x += (right - left) * self.movement_speed * dt
            self.staff_x = max(
                self.rect.left + 12, min(self.rect.right - 12, self.staff_x)
            )
            return
        for projectile in self.projectiles:
            if not projectile.finished:
                self._advance_projectile(projectile, dt)
        if all(projectile.finished for projectile in self.projectiles):
            self.finish(
                *(projectile.score for projectile in self.projectiles),
                target_hits=tuple(
                    projectile.target_index for projectile in self.projectiles
                ),
            )

    def _advance_projectile(self, projectile, dt):
        """Resolve o primeiro alvo cruzado ou marca erro ao sair da arena."""
        previous = projectile.position.copy()
        projectile.position += projectile.velocity * dt
        # De baixo para cima: o primeiro alvo cruzado absorve o projétil.
        for target_index in reversed(range(len(self.targets))):
            target = self.targets[target_index]
            if previous.y >= target.y >= projectile.position.y:
                fraction = (previous.y - target.y) / (
                    previous.y - projectile.position.y
                )
                crossing_x = (
                    previous.x + (projectile.position.x - previous.x) * fraction
                )
                if abs(crossing_x - target.x) <= target.radius:
                    projectile.position.update(crossing_x, target.y)
                    projectile.score = precision(crossing_x - target.x, target.radius)
                    if projectile.score > 0:
                        projectile.target_index = target_index
                    projectile.finished = True
                    target.flash_time = 0.25
                    return
        if not self.rect.collidepoint(projectile.position):
            projectile.finished = True

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        for target in self.targets:
            color = BLUE if target.flash_time > 0 else WHITE
            pygame.draw.ellipse(
                surface,
                color,
                (target.x - target.radius, target.y - 4, target.radius * 2, 8),
                1,
            )
            pygame.draw.circle(surface, RED, (round(target.x), round(target.y)), 2)
        x, bottom = round(self.staff_x), self.rect.bottom - 3
        pygame.draw.line(surface, WHITE, (x, bottom), (x, bottom - 21), 3)
        pygame.draw.circle(surface, BLUE, (x, bottom - 24), 5, 2)
        for projectile in self.projectiles:
            pygame.draw.circle(
                surface, BLUE, projectile.position, 3, 0 if projectile.finished else 1
            )

    def debug_regions(self):
        """Expõe nomes, retângulos e dados simples para a inspeção F3."""
        regions = super().debug_regions()
        regions.append(
            (
                "Staff",
                (self.staff_x - 7, self.rect.bottom - 34, 14, 34),
                {"x": round(self.staff_x, 2), "spread_speed": self.spread_speed},
            )
        )
        for index, target in enumerate(self.targets):
            regions.append(
                (
                    f"Magic target {index + 1}",
                    (target.x - target.radius, target.y - 4, target.radius * 2, 8),
                    {"radius": target.radius, "speed": target.speed},
                )
            )
        for index, projectile in enumerate(self.projectiles):
            regions.append(
                (
                    f"Magic projectile {index + 1}",
                    (projectile.position.x - 4, projectile.position.y - 4, 8, 8),
                    {
                        "score": round(projectile.score, 3),
                        "finished": projectile.finished,
                        "target_index": projectile.target_index,
                    },
                )
            )
        return regions
