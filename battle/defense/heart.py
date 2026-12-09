"""Movimento livre; gravidade e salto só são usados no primeiro ataque do sapo."""

import pygame


class Heart:
    """Movimento livre ou salto; limites da arena e timer de invulnerabilidade."""

    speed = 145
    radius = 5
    gravity = 650
    jump_speed = 245

    def __init__(self, arena, gravity_enabled=False):
        self.arena = arena
        self.gravity_enabled = gravity_enabled
        self.position = pygame.Vector2(arena.center)
        self.vertical_speed = 0
        self.keys = set()
        self.invulnerability = 0
        if gravity_enabled:
            self.position.y = arena.bottom - self.radius

    def handle_event(self, event):
        """Mantém teclas de movimento e aceita salto só quando está no chão."""
        if event.type == pygame.KEYUP:
            self.keys.discard(event.key)
        elif event.type == pygame.KEYDOWN:
            self.keys.add(event.key)
            if self.gravity_enabled and event.key in (
                pygame.K_UP,
                pygame.K_w,
                pygame.K_SPACE,
            ):
                if self.position.y >= self.arena.bottom - self.radius - 1:
                    self.vertical_speed = -self.jump_speed

    def update(self, dt):
        """Aplica movimento normalizado ou gravidade e limita a posição à arena."""
        self.invulnerability = max(0, self.invulnerability - dt)
        horizontal = bool(self.keys & {pygame.K_RIGHT, pygame.K_d}) - bool(
            self.keys & {pygame.K_LEFT, pygame.K_a}
        )
        vertical = bool(self.keys & {pygame.K_DOWN, pygame.K_s}) - bool(
            self.keys & {pygame.K_UP, pygame.K_w}
        )
        if self.gravity_enabled:
            self.vertical_speed += self.gravity * dt
            self.position += (
                pygame.Vector2(horizontal * self.speed, self.vertical_speed) * dt
            )
        else:
            direction = pygame.Vector2(horizontal, vertical)
            if direction.length_squared():
                self.position += direction.normalize() * self.speed * dt
        self.position.x = max(
            self.arena.left + self.radius,
            min(self.arena.right - self.radius, self.position.x),
        )
        self.position.y = max(
            self.arena.top + self.radius,
            min(self.arena.bottom - self.radius, self.position.y),
        )
        if (
            self.position.y >= self.arena.bottom - self.radius
            and self.vertical_speed > 0
        ):
            self.vertical_speed = 0

    def draw(self, surface):
        """Desenha o coração piscando enquanto está invulnerável."""
        if self.invulnerability > 0 and int(self.invulnerability * 14) % 2:
            return
        x, y = self.position
        points = [
            (x, y + 6),
            (x - 7, y - 1),
            (x - 7, y - 4),
            (x - 4, y - 6),
            (x, y - 3),
            (x + 4, y - 6),
            (x + 7, y - 4),
            (x + 7, y - 1),
        ]
        pygame.draw.polygon(surface, (255, 40, 50), points)
