"""Compara pixels das telas locais antes/depois de uma refatoração, sem chamar IA."""

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame
from game import GameApp


def capture_screen_hashes():
    app = GameApp()
    snapshots = {}

    def capture(name):
        app.draw()
        pixels = pygame.image.tobytes(app.viewport.canvas, "RGB")
        snapshots[name] = hashlib.sha256(pixels).hexdigest()

    for scene in ("title", "settings", "enemies"):
        app.show_scene(scene)
        capture(scene)
    for enemy_key in ("frog", "knight", "skeleton"):
        for action in (None, "FIGHT", "ACT", "ITEM", "MERCY"):
            app.start_battle(enemy_key)
            if action:
                app.controller.select_action(action)
                app.battle_screen._refresh_dialogue()
            capture(f"{enemy_key}/{action or 'menu'}")
        app.controller.act_convinced = True
        app.battle_screen._refresh_dialogue()
        capture(f"{enemy_key}/mercy_ready")
        app.controller.spare_enemy()
        app.battle_screen._refresh_dialogue()
        app.update(0.5)
        capture(f"{enemy_key}/victory")
    return snapshots


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--save", action="store_true")
    args = parser.parse_args()
    pygame.init()
    try:
        current = capture_screen_hashes()
    finally:
        pygame.quit()
    if args.save:
        args.path.write_text(json.dumps(current, indent=2), encoding="utf-8")
        print(f"Baseline salva: {len(current)} telas.")
        return 0
    baseline = json.loads(args.path.read_text(encoding="utf-8"))
    differences = [
        name
        for name in baseline.keys() | current.keys()
        if baseline.get(name) != current.get(name)
    ]
    if differences:
        print("Telas diferentes:", ", ".join(differences))
        return 1
    print(f"Paridade visual confirmada: {len(current)} telas identicas.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
