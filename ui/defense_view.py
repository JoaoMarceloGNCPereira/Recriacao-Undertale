"""Painel da defesa e regiões de inspeção, sem regras de vida."""

import pygame
from battle.defense.round import DefenseRound
from ui.panel import Panel


class DefenseView:
    """Apresentação da sessão e regiões de inspeção, sem regras de vida."""

    def __init__(self, fonts):
        self.fonts = fonts
        self.panel = Panel((96, 200, 448, 186), padding=10, border_width=4)
        self.round = None

    def start(self, controller, pattern_class=None):
        """Prepara uma sessão visual usando os dados recebidos do controlador."""
        self.round = DefenseRound(
            self.panel.content_rect,
            controller.enemy_theme,
            controller.previous_pattern,
            pattern_class=pattern_class,
        )
        controller.previous_pattern = type(self.round.pattern).__name__

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        self.panel.draw(surface)
        if self.round is None:
            return
        session = self.round
        clip = surface.get_clip()
        surface.set_clip(self.panel.content_rect)
        session.pattern.draw(surface)
        session.heart.draw(surface)
        if session.elapsed < session.introduction:
            label = self.fonts.get_font(18).render(
                session.pattern.name, False, (255, 220, 80)
            )
            surface.blit(label, label.get_rect(center=self.panel.content_rect.center))
        surface.set_clip(clip)
        hint = "SETAS/WASD: MOVER" + (
            " | CIMA/ESPACO: PULAR" if session.heart.gravity_enabled else ""
        )
        surface.blit(
            self.fonts.get_font(11).render(hint, False, (255, 255, 255)), (96, 25)
        )

    def debug_regions(self):
        """Expõe nomes, retângulos e dados simples para a inspeção F3."""
        if self.round is None:
            return []
        session = self.round
        point = session.heart.position
        regions = [
            (
                "Defense Panel",
                self.panel.rect,
                {
                    "pattern": type(session.pattern).__name__,
                    "elapsed": round(session.elapsed, 2),
                    "duration": session.pattern.duration,
                },
            ),
            (
                "Heart",
                (point.x - 7, point.y - 7, 14, 14),
                {
                    "gravity": session.heart.gravity_enabled,
                    "invulnerability": round(session.heart.invulnerability, 2),
                },
            ),
        ]
        for index, projectile in enumerate(session.pattern.projectiles):
            point, radius = projectile.position, projectile.radius
            regions.append(
                (
                    f"Enemy projectile {index}",
                    (point.x - radius, point.y - radius, radius * 2, radius * 2),
                    {"velocity": tuple(round(v, 2) for v in projectile.velocity)},
                )
            )
        for index, segment in enumerate(session.pattern.segments):
            rect = pygame.Rect(
                min(segment.start.x, segment.end.x),
                min(segment.start.y, segment.end.y),
                abs(segment.end.x - segment.start.x) + 1,
                abs(segment.end.y - segment.start.y) + 1,
            ).inflate(segment.width, segment.width)
            regions.append(
                (
                    f"Enemy obstacle {index}",
                    rect,
                    {"active": segment.active, "width": segment.width},
                )
            )
        return regions
