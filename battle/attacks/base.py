"""Pequeno ciclo comum: entrada, tempo, resultado e atualização sem bloquear."""

import pygame

from battle.attacks.result import AttackResult

WHITE = (255, 255, 255)
RED = (255, 55, 55)
BLUE = (30, 190, 255)
GREEN = (50, 240, 100)


def precision(distance, tolerance):
    """A distância é medida em relação ao centro; fora da tolerância vale zero."""
    return max(0.0, min(1.0, 1 - abs(distance) / tolerance))


def reflected_position(start, speed, elapsed, lower, upper):
    """Vai e volta entre limites, mesmo se um frame atravessar a extremidade."""
    span = upper - lower
    phase = (start - lower + speed * elapsed) % (2 * span)
    return lower + (phase if phase <= span else 2 * span - phase)


class PlayerAttack:
    """Base pequena. As subclasses implementam somente movimento e desenho da arma."""

    title = ""
    controls = ""
    time_limit = 5.0
    shot_count = 1

    def __init__(self, rect):
        self.rect = pygame.Rect(rect)
        self.elapsed = 0.0
        self.fired = False
        self.result = None
        self.held_keys = set()

    def release_controls(self):
        self.held_keys.clear()

    def handle_event(self, event, mouse_position=None):
        if self.result is not None:
            return
        if event.type == pygame.KEYUP:
            self.held_keys.discard(event.key)
        elif event.type == pygame.KEYDOWN:
            self.held_keys.add(event.key)
            if event.key in (pygame.K_RETURN, pygame.K_SPACE) and not getattr(
                event, "repeat", False
            ):
                self.fire()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if mouse_position is not None and self.rect.collidepoint(mouse_position):
                self.fire()

    def update(self, dt):
        # Passos pequenos evitam projéteis atravessarem alvos em frames demorados.
        remaining = max(0, dt)
        while remaining > 0 and self.result is None:
            step = min(remaining, 1 / 120)
            self.elapsed += step
            self.update_motion(step)
            if not self.fired and self.elapsed >= self.time_limit:
                self.finish(*([0.0] * self.shot_count))
            remaining -= step

    def finish(self, *scores, target_hits=()):
        if self.result is None:
            self.result = AttackResult(
                tuple(max(0.0, min(1.0, value)) for value in scores), target_hits
            )

    def fire(self):
        raise NotImplementedError

    def update_motion(self, dt):
        raise NotImplementedError

    def draw(self, surface):
        raise NotImplementedError

    def debug_regions(self):
        return [
            (
                type(self).__name__,
                self.rect,
                {
                    "elapsed": round(self.elapsed, 2),
                    "fired": self.fired,
                    "time_limit": self.time_limit,
                    "accuracy": (
                        None if self.result is None else round(self.result.accuracy, 3)
                    ),
                },
            )
        ]
