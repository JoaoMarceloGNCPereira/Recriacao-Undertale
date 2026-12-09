"""Colisão de círculos e segmentos: o desenho acompanha a área que causa dano."""

from dataclasses import dataclass
import pygame

WHITE = (255, 255, 255)
BLUE = (40, 180, 255)
GREEN = (80, 220, 100)
WARNING = (255, 200, 60)


def touches_segment(point, radius, start, end, width):
    """Calcula contato pelo ponto mais próximo da linha, inclusive em diagonais."""
    direction = end - start
    # A projeção indica onde o ponto cai na reta; limitar a 0–1 inclui as pontas.
    fraction = (
        0
        if direction.length_squared() == 0
        else max(0, min(1, (point - start).dot(direction) / direction.length_squared()))
    )
    return point.distance_to(start + direction * fraction) <= radius + width / 2


@dataclass
class Segment:
    """Obstáculo entre dois pontos; active=False representa um aviso sem dano."""

    start: pygame.Vector2
    end: pygame.Vector2
    width: int = 5
    color: tuple = WHITE
    active: bool = True

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        pygame.draw.line(surface, self.color, self.start, self.end, self.width)


class Projectile:
    """Projétil simples; aceleração permite gotas com gravidade."""

    def __init__(
        self,
        position,
        velocity,
        radius=5,
        color=WHITE,
        acceleration=(0, 0),
        trail=False,
    ):
        self.position = pygame.Vector2(position)
        self.velocity = pygame.Vector2(velocity)
        self.acceleration = pygame.Vector2(acceleration)
        self.radius = radius
        self.color = color
        self.age = 0
        self.trail = []
        self.has_trail = trail

    def update(self, dt):
        """Integra aceleração/velocidade e guarda o rastro curto quando habilitado."""
        self.age += dt
        if self.has_trail:
            self.trail.append(self.position.copy())
            self.trail = self.trail[-32:]
        self.velocity += self.acceleration * dt
        self.position += self.velocity * dt

    def draw(self, surface):
        """Desenha rastro translúcido e corpo circular do projétil."""
        if self.has_trail and len(self.trail) > 1:
            # Surface com alpha evita que o rastro esconda o coração/obstáculos.
            overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            for index, point in enumerate(self.trail):
                pygame.draw.circle(
                    overlay,
                    (*self.color, int(65 * index / len(self.trail))),
                    point,
                    self.radius,
                )
            surface.blit(overlay, (0, 0))
        pygame.draw.circle(surface, self.color, self.position, self.radius)


def draw_sword(surface, start, end, color=WHITE):
    """Desenha lâmina e guarda seguindo o mesmo segmento usado na colisão."""
    pygame.draw.line(surface, color, start, end, 4)
    direction = end - start
    if direction.length_squared() > 0:
        normal = direction.normalize().rotate(90) * 8
        guard = start + direction * 0.15
        pygame.draw.line(surface, color, guard - normal, guard + normal, 3)
