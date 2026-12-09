"""Gera três capturas dos sprites no menu de batalha, sem IA."""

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
        app = GameApp()
        for enemy in ("frog", "knight", "skeleton"):
            app.start_battle(enemy)
            app.draw()
            pygame.image.save(
                app.viewport.canvas, str(directory / f"sprite_{enemy}.png")
            )
        print("Capturas dos três inimigos salvas em artifacts/previews/.")
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
