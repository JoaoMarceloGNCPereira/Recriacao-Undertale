"""Base compartilhada pelos padrões; cada subclasse cuida de sua sequência."""

import pygame
from battle.defense.geometry import Segment, touches_segment, WHITE


class DefensePattern:
    """Base dos padrões: geometria e contato, sem aplicar dano ao jogador."""

    name = ""
    gravity_enabled = False
    duration = 8.0
    damage = 3

    def __init__(self, arena, random_source):
        self.arena = arena
        self.random = random_source
        self.elapsed = 0
        self.projectiles = []
        self.segments = []

    def segment(self, start, end, width=5, color=WHITE, active=True):
        """Acrescenta uma linha desenhável; avisos usam active=False e não colidem."""
        self.segments.append(
            Segment(pygame.Vector2(start), pygame.Vector2(end), width, color, active)
        )

    def update(self, dt, heart):
        """Avança projéteis, remove os externos e reconstrói os segmentos."""
        self.elapsed += dt
        self.segments.clear()
        for projectile in self.projectiles:
            projectile.update(dt)
        bounds = self.arena.inflate(100, 100)
        self.projectiles = [
            p
            for p in self.projectiles
            if p.age < 12 and bounds.collidepoint(p.position)
        ]
        self.step(dt, heart)

    def step(self, dt, heart):
        """Contrato: subclasses constroem obstáculos usando dt e a posição do coração."""
        raise NotImplementedError

    def collides(self, heart):
        """Testa contato com obstáculos ativos, ignorando avisos sem dano."""
        return any(
            heart.position.distance_to(p.position) <= heart.radius + p.radius
            for p in self.projectiles
        ) or any(
            segment.active
            and touches_segment(
                heart.position, heart.radius, segment.start, segment.end, segment.width
            )
            for segment in self.segments
        )

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        for projectile in self.projectiles:
            projectile.draw(surface)
        for segment in self.segments:
            segment.draw(surface)
