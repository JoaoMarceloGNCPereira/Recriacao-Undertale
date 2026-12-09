"""Salva capturas dos quatro minijogos e um resultado, sem chave nem rede.

Execute: .venv/Scripts/python.exe tests/check_player_attacks.py
As posições ajustadas abaixo são apenas para apresentar fases visíveis nas prints.
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame

from game import GameApp


def main():
    directory = Path(__file__).resolve().parents[1] / "artifacts" / "previews"
    directory.mkdir(parents=True, exist_ok=True)
    pygame.init()
    try:
        app = GameApp(start_scene="battle")
        for weapon_type in ("sword", "bow", "axe", "staff"):
            app.start_battle("frog")
            weapon = next(
                item
                for item in app.controller.backpack.items
                if getattr(item, "weapon_type", None) == weapon_type
            )
            app.controller.backpack.equip_weapon(weapon)
            app.controller.select_action("FIGHT")
            app.battle_screen._refresh_dialogue()
            attack = app.battle_screen.attack_view.attack
            if weapon_type == "bow":
                attack.random.seed(7)
                attack.update(0.8)
            else:
                attack.update(0.8)
            if weapon_type in ("axe", "staff"):
                attack.fire()
                attack.update(0.35 if weapon_type == "axe" else 0.18)
            app.draw()
            pygame.image.save(
                app.viewport.canvas, str(directory / f"attack_{weapon_type}.png")
            )
            if weapon_type == "sword":
                attack.pointer_x = attack.rect.centerx
                attack.fire()
                app.update(0.01)
                app.update(0.7)
                app.draw()
                pygame.image.save(
                    app.viewport.canvas, str(directory / "attack_result.png")
                )
        print(f"Cinco capturas salvas em {directory}")
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
