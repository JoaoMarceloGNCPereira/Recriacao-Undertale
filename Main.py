"""Ponto de entrada: opções de execução e abertura da janela."""

import argparse

import pygame

from game import GameApp
from ui.layout import DEFAULT_WINDOW_SIZE
from config import (
    AUDIO_SAMPLE_RATE,
    AUDIO_SAMPLE_FORMAT,
    AUDIO_CHANNELS,
    AUDIO_BUFFER_SIZE,
)


def main():
    """Interpreta argumentos, inicia Pygame e garante encerramento mesmo após erro."""
    parser = argparse.ArgumentParser(description="Prototipo da interface de batalha")
    parser.add_argument("--width", type=int, help="Largura inicial da janela em pixels")
    parser.add_argument("--height", type=int, help="Altura inicial da janela em pixels")
    parser.add_argument(
        "--self-test", action="store_true", help="Verificação offline e encerramento"
    )
    parser.add_argument(
        "--report",
        default="artifacts/previews/self_test.json",
        help="Saída JSON de --self-test",
    )
    args = parser.parse_args()
    width = args.width if args.width is not None else DEFAULT_WINDOW_SIZE[0]
    height = args.height if args.height is not None else DEFAULT_WINDOW_SIZE[1]
    if width < 320 or height < 240:
        parser.error("Use uma janela de pelo menos 320 x 240 pixels.")

    pygame.mixer.pre_init(
        frequency=AUDIO_SAMPLE_RATE,
        size=AUDIO_SAMPLE_FORMAT,
        channels=AUDIO_CHANNELS,
        buffer=AUDIO_BUFFER_SIZE,
    )
    pygame.init()
    try:
        if args.self_test:
            from diagnostics import run_self_test

            return run_self_test(args.report)
        # O tamanho padrão se adapta ao monitor. Argumentos explícitos prevalecem.
        if args.width is None and args.height is None:
            desktop = pygame.display.get_desktop_sizes()[0]
            scale = min(
                1, max(1, desktop[0] - 80) / width, max(1, desktop[1] - 80) / height
            )
            width, height = max(1, int(width * scale)), max(1, int(height * scale))
        GameApp((width, height)).run()
    finally:
        pygame.quit()


if __name__ == "__main__":
    raise SystemExit(main())
