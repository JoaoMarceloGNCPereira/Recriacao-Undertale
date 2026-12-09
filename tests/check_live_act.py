"""Teste manual com IA real, dirigido pelos mesmos eventos da interface gráfica."""

import argparse
import os
import sys
import time
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pygame

from battle.controller import BattleState
from game import GameApp


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--message",
        default="Você parece um sapo muito gentil. Não quero lutar; podemos conversar em paz?",
    )
    parser.add_argument(
        "--screenshot", help="Salvar a primeira página da resposta em PNG"
    )
    parser.add_argument(
        "--enemy", choices=("frog", "knight", "skeleton"), default="frog"
    )
    args = parser.parse_args()
    pygame.init()
    try:
        app = GameApp(start_scene="battle", enemy_key=args.enemy)
        app.process_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT))
        app.process_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        app.process_event(pygame.event.Event(pygame.TEXTINPUT, text=args.message))
        app.process_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        deadline = time.monotonic() + 45
        clock = pygame.time.Clock()
        frames = 0
        while (
            time.monotonic() < deadline
            and app.controller.state == BattleState.ACT_WAITING
        ):
            for event in pygame.event.get():
                app.process_event(event)
            app.update(clock.tick(60) / 1000)
            app.draw()
            frames += 1
        if app.controller.state != BattleState.ACT_RESPONSE:
            print("A resposta nao chegou dentro de 45 segundos.")
            return 1
        app.update(60)  # Completa a digitação para a captura; não espera 60 segundos.
        app.draw()
        if args.screenshot:
            screenshot_path = Path(args.screenshot)
            screenshot_path.parent.mkdir(parents=True, exist_ok=True)
            pygame.image.save(app.window, str(screenshot_path))
        print(f"Frames desenhados durante a espera: {frames}")
        print(f"Convencimento: {app.controller.act_score}%")
        print(app.controller.act_text)
        return 1 if app.controller.act_error else 0
    finally:
        pygame.quit()


if __name__ == "__main__":
    raise SystemExit(main())
