"""Machado: a altura do lançamento precisa antecipar a chegada ao alvo móvel."""

import pygame

from battle.attacks.base import PlayerAttack, WHITE, RED, precision, reflected_position


class AxeAttack(PlayerAttack):
    """Lançamento horizontal giratório; precisão é medida na chegada ao alvo."""

    title = "MACHADO"
    controls = "W/S OU CIMA/BAIXO: MOVER | ENTER / ESPACO: LANCAR"
    flight_speed = 420
    movement_speed = 130
    target_speed = 140
    target_half_height = 22

    def __init__(self, rect):
        super().__init__(rect)
        self.position = pygame.Vector2(self.rect.left + 22, self.rect.centery)
        self.target_x = self.rect.right - 18
        self.target_y = float(self.rect.centery)
        self.rotation = 0.0
        self.image = pygame.Surface((34, 40), pygame.SRCALPHA)
        pygame.draw.line(self.image, WHITE, (12, 4), (12, 35), 3)
        pygame.draw.polygon(
            self.image, WHITE, [(13, 5), (29, 2), (29, 21), (13, 16)], 2
        )

    def fire(self):
        """Confirma a tentativa uma vez; a arma resolve agora ou após o voo."""
        self.fired = True

    def update_motion(self, dt):
        """Atualiza posições e acertos da arma no subpasso atual."""
        self.target_y = reflected_position(
            self.rect.centery,
            self.target_speed,
            self.elapsed,
            self.rect.top + self.target_half_height,
            self.rect.bottom - self.target_half_height,
        )
        if not self.fired:
            up = bool(self.held_keys & {pygame.K_w, pygame.K_UP})
            down = bool(self.held_keys & {pygame.K_s, pygame.K_DOWN})
            self.position.y += (down - up) * self.movement_speed * dt
            self.position.y = max(
                self.rect.top + 18, min(self.rect.bottom - 18, self.position.y)
            )
        else:
            self.position.x += self.flight_speed * dt
            self.rotation -= 720 * dt
            if self.position.x >= self.target_x:
                self.position.x = self.target_x
                self.finish(
                    precision(self.position.y - self.target_y, self.target_half_height)
                )

    def draw(self, surface):
        """Desenha o estado atual, sem aplicar dano ou avançar os timers."""
        x, y = round(self.target_x), round(self.target_y)
        pygame.draw.line(
            surface,
            WHITE,
            (x, y - self.target_half_height),
            (x, y + self.target_half_height),
            5,
        )
        pygame.draw.rect(surface, RED, (x - 5, y - 4, 10, 8))
        rotated = pygame.transform.rotate(self.image, self.rotation)
        surface.blit(rotated, rotated.get_rect(center=self.position))

    def debug_regions(self):
        """Expõe nomes, retângulos e dados simples para a inspeção F3."""
        return super().debug_regions() + [
            (
                "Axe",
                (self.position.x - 17, self.position.y - 20, 34, 40),
                {"rotation": round(self.rotation), "flight_speed": self.flight_speed},
            ),
            (
                "Axe target",
                (
                    self.target_x - 5,
                    self.target_y - self.target_half_height,
                    10,
                    self.target_half_height * 2,
                ),
                {"speed": self.target_speed},
            ),
        ]
