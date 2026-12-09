"""Atalhos temporários de F3 para experimentar qualquer defesa sem sorteio."""

import pygame

from battle.defense.round import PATTERNS
from ui import theme


class AttackLauncher:
    """Dez botões laterais em coordenadas lógicas; só existem no modo de inspeção."""

    labels = {
        "JumpingFrog": "SAPO PULA",
        "FrogRain": "CHUVA",
        "FrogTongue": "LINGUA",
        "SwordVolley": "RAJADA",
        "SwingingSwords": "GIRATORIAS",
        "EmbeddedSwords": "FINCADAS",
        "BoneTunnel": "OSSOS",
        "StaffBarrage": "CAJADO",
        "MagicBeams": "FEIXES",
        "SeekingEnergy": "ESFERAS",
    }

    def __init__(self):
        self.buttons = []
        entries = [
            (enemy, pattern)
            for enemy, patterns in PATTERNS.items()
            for pattern in patterns
        ]
        for index, (enemy, pattern) in enumerate(entries):
            label = self.labels[pattern.__name__]
            x = 4 if index < 5 else 548
            rect = pygame.Rect(x, 208 + (index % 5) * 33, 88, 28)
            self.buttons.append((rect, label, enemy, pattern))

    def handle_event(self, event, position):
        """Devolve inimigo e padrão somente ao clicar num botão lateral de teste."""
        if (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and position is not None
        ):
            for rect, label, enemy, pattern in self.buttons:
                if rect.collidepoint(position):
                    return enemy, pattern
        return None

    def draw(self, surface, fonts):
        """Mostra os dez atalhos temporários sem executar nenhuma seleção."""
        font = fonts.get_font(11)
        for x in (4, 548):
            surface.blit(font.render("TESTAR", False, theme.YELLOW), (x + 8, 192))
        for rect, label, enemy, pattern in self.buttons:
            pygame.draw.rect(surface, theme.BLACK, rect)
            pygame.draw.rect(surface, theme.YELLOW, rect, 1)
            rendered = font.render(label, False, theme.WHITE)
            surface.blit(rendered, rendered.get_rect(center=rect.center))
