"""Capturas dos dez padrões, sem API. Saída em artifacts/previews/."""

import os
import sys
import random
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pygame
from game import GameApp
from battle.defense.round import DefenseRound, PATTERNS


def main():
    directory = Path(__file__).resolve().parents[1] / "artifacts" / "previews"
    directory.mkdir(parents=True, exist_ok=True)
    pygame.init()
    try:
        app = GameApp(start_scene="battle")
        for enemy, patterns in PATTERNS.items():
            for pattern in patterns:
                app.start_battle(enemy)
                app.controller.start_defense()
                app.battle_screen._refresh_dialogue()
                view = app.battle_screen.defense_view
                session = DefenseRound(
                    view.panel.content_rect,
                    enemy,
                    random_source=random.Random(12),
                    pattern_class=pattern,
                )
                view.round = session
                for _ in range(100 if pattern.__name__ == "MagicBeams" else 160):
                    session.update(1 / 60, app.controller.receive_enemy_hit)
                app.draw()
                pygame.image.save(
                    app.viewport.canvas,
                    str(directory / f"defense_{pattern.__name__}.png"),
                )
        app.inspector.enabled = True
        app.draw()
        pygame.image.save(app.viewport.canvas, str(directory / "defense_launcher.png"))
        print(f"Dez padrões e o seletor F3 salvos em {directory}")
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
