"""Verifica se os módulos principais inicializam e conseguem desenhar um frame."""

import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame
from game import GameApp


def main():
    pygame.init()
    try:
        app = GameApp(start_scene="battle")
        app.draw()
        app.process_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        app.update(0.1)
        app.draw()
        app.process_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        app.draw()
    finally:
        pygame.quit()

    print("Smoke test passed")


if __name__ == "__main__":
    main()
