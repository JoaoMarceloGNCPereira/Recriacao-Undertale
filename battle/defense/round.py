"""Sessão de defesa: escolha variada, introdução, coração e colisões."""

import random
from battle.defense.heart import Heart
from battle.defense.frog import JumpingFrog, FrogRain, FrogTongue
from battle.defense.knight import SwordVolley, SwingingSwords, EmbeddedSwords
from battle.defense.skeleton import BoneTunnel, StaffBarrage, MagicBeams, SeekingEnergy

PATTERNS = {
    "frog": (JumpingFrog, FrogRain, FrogTongue),
    "knight": (SwordVolley, SwingingSwords, EmbeddedSwords),
    "skeleton": (BoneTunnel, StaffBarrage, MagicBeams, SeekingEnergy),
}


class DefenseRound:
    """Coordena preparação, coração, padrão, subpassos e término da defesa."""

    introduction = 0.8

    def __init__(
        self,
        arena,
        enemy_key,
        previous_pattern=None,
        random_source=None,
        pattern_class=None,
    ):
        self.random = random_source or random.Random()
        choices = [
            pattern
            for pattern in PATTERNS[enemy_key]
            if pattern.__name__ != previous_pattern
        ]
        selected = pattern_class or self.random.choice(choices)
        self.pattern = selected(arena, self.random)
        self.heart = Heart(arena, self.pattern.gravity_enabled)
        # Mostra os obstáculos iniciais durante a preparação, antes da colisão.
        self.pattern.step(0, self.heart)
        self.elapsed = 0
        self.finished = False

    def update(self, dt, on_hit):
        """Avança preparação e defesa; on_hit informa se o jogador sobreviveu."""
        remaining = max(0, dt)
        while remaining > 0 and not self.finished:
            step = min(remaining, 1 / 120)
            self.elapsed += step
            if self.elapsed >= self.introduction:
                self.heart.update(step)
                self.pattern.update(step, self.heart)
                if self.heart.invulnerability <= 0 and self.pattern.collides(
                    self.heart
                ):
                    self.heart.invulnerability = 0.9
                    if not on_hit(self.pattern.damage):
                        self.finished = True
            if self.elapsed >= self.introduction + self.pattern.duration:
                self.finished = True
            remaining -= step
