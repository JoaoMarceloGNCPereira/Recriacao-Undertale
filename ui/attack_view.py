"""Apresentação do minijogo: painel, instruções e breve leitura do resultado."""

import pygame

from battle.attacks.factory import create_attack
from ui import theme


class AttackView:
    """Guarda a animação atual; vida e durabilidade pertencem ao controlador."""

    RESULT_DELAY = 0.65

    def __init__(self, panel, fonts):
        self.panel = panel
        self.fonts = fonts
        content = panel.content_rect
        self.arena = pygame.Rect(
            content.x, content.y + 18, content.width, content.height - 36
        )
        self.attack = None
        self.result_time = 0

    def start(self, weapon_type):
        self.attack = create_attack(weapon_type, self.arena)
        self.result_time = 0

    def clear(self):
        self.attack = None
        self.result_time = 0

    @property
    def can_cancel(self):
        return (
            self.attack is not None
            and not self.attack.fired
            and self.attack.result is None
        )

    @property
    def can_finish(self):
        return (
            self.attack is not None
            and self.attack.result is not None
            and self.result_time >= self.RESULT_DELAY
        )

    def update(self, dt):
        if self.attack is None:
            return None
        if self.attack.result is None:
            self.attack.update(dt)
        else:
            self.result_time += dt
        return self.attack.result

    def draw(self, surface, damage):
        self.panel.draw(surface)
        if self.attack is None:
            return
        content = self.panel.content_rect
        attack = self.attack
        header = (
            f"{attack.title} | TEMPO: {max(0, attack.time_limit - attack.elapsed):.1f}s"
        )
        if attack.fired:
            header = f"{attack.title} | ATAQUE EM CURSO"
        footer = attack.controls
        color = theme.WHITE
        if attack.result is not None:
            accuracy = attack.result.accuracy
            label = (
                "ERROU"
                if accuracy <= 0
                else ("PERFEITO!" if accuracy >= 0.95 else "ACERTOU")
            )
            header = f"{label} | PRECISAO: {accuracy:.0%} | DANO: {damage}"
            color = theme.YELLOW if accuracy >= 0.95 else theme.WHITE
            footer = "ENTER / CLIQUE: CONTINUAR" if self.can_finish else "..."
            if len(attack.result.scores) == 3:
                bonus = attack.result.target_bonus
                header += f" | BONUS: +{bonus:.0%}"
                footer = (
                    " / ".join(f"{score:.0%}" for score in attack.result.scores)
                    + " | "
                    + footer
                )
        font = self.fonts.get_font(11)
        surface.blit(font.render(header, False, color), content.topleft)
        previous_clip = surface.get_clip()
        surface.set_clip(self.arena.clip(previous_clip))
        attack.draw(surface)
        surface.set_clip(previous_clip)
        surface.blit(
            font.render(footer, False, theme.WHITE), (content.x, content.bottom - 12)
        )

    def debug_regions(self):
        if self.attack is None:
            return []
        return [
            (
                "Attack Panel",
                self.panel.rect,
                {
                    "children": type(self.attack).__name__,
                    "border_width": self.panel.border_width,
                },
            ),
            *self.attack.debug_regions(),
        ]
