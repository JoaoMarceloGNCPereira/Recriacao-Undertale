"""Espada: confirmar quando o ponteiro estiver perto do centro da faixa."""

import pygame

from battle.attacks.base import (
    PlayerAttack,
    WHITE,
    RED,
    GREEN,
    precision,
    reflected_position,
)


class SwordAttack(PlayerAttack):
    """Espada percorre uma faixa e congela no ponto confirmado pelo jogador."""

    title = "ESPADA"
    controls = "ENTER / ESPACO / CLIQUE: GOLPEAR"
    speed = 260

    def __init__(self, rect):
        super().__init__(rect)
        self.pointer_x = float(self.rect.left + 16)

    def fire(self):
        """Confirma a tentativa uma vez; a arma resolve agora ou após o voo."""
        if self.fired:
            return
        self.fired = True
        self.finish(
            precision(self.pointer_x - self.rect.centerx, self.rect.width / 2 - 16)
        )

    def update_motion(self, dt):
        """Atualiza posições e acertos da arma no subpasso atual."""
        self.pointer_x = reflected_position(
            self.rect.left + 16,
            self.speed,
            self.elapsed,
            self.rect.left + 16,
            self.rect.right - 16,
        )

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        area = self.rect
        bar = pygame.Rect(area.x + 16, area.y + 4, area.width - 32, 12)
        pygame.draw.rect(surface, RED, bar, 2)
        for fraction, color in (
            (0.65, (255, 150, 0)),
            (0.3, (255, 235, 0)),
            (0.06, GREEN),
        ):
            zone = pygame.Rect(0, bar.y, max(4, int(bar.width * fraction)), bar.height)
            zone.centerx = bar.centerx
            pygame.draw.rect(surface, color, zone)
        x = round(self.pointer_x)
        top = area.y + 26
        pygame.draw.polygon(
            surface, WHITE, [(x, top), (x - 4, top + 45), (x + 4, top + 45)], 2
        )
        pygame.draw.rect(surface, WHITE, (x - 12, top + 46, 24, 5), 2)
        pygame.draw.line(surface, WHITE, (x, top + 51), (x, top + 65), 4)
        if self.result is not None:
            pygame.draw.line(
                surface,
                GREEN if self.result.accuracy >= 0.9 else WHITE,
                (x - 16, top + 62),
                (x + 16, top + 20),
                3,
            )

    def debug_regions(self):
        """Expõe nomes, retângulos e dados simples para a inspeção F3."""
        return super().debug_regions() + [
            (
                "Sword pointer",
                (self.pointer_x - 12, self.rect.y + 26, 24, 65),
                {"x": round(self.pointer_x, 2), "speed": self.speed},
            )
        ]
