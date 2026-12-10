"""Verificação offline usada para validar também o executável empacotado."""

import json
import traceback
from pathlib import Path

import pygame
from app_paths import resource_path
from battle.attacks.factory import create_attack
from battle.defense.round import DefenseRound, PATTERNS
from game import GameApp


def run_self_test(report_path):
    """Não envia mensagens nem lê chaves. O relatório permite testar sem console."""
    report = {"passed": False}
    try:
        # Importações tardias precisam estar disponíveis mesmo no build sem console.
        from google import genai
        from dotenv import load_dotenv

        app = GameApp()
        report["game_title"] = pygame.display.get_caption()[0]
        sprites = 0
        patterns = 0
        for enemy, choices in PATTERNS.items():
            app.start_battle(enemy)
            app.draw()
            if app.battle_screen.enemy_sprite.image is None:
                raise RuntimeError("Sprite ausente")
            sprites += 1
            for pattern in choices:
                session = DefenseRound(
                    app.battle_screen.defense_view.panel.content_rect,
                    enemy,
                    pattern_class=pattern,
                )
                session.update(0.9, lambda damage: True)
                session.pattern.draw(app.viewport.canvas)
                patterns += 1
        for weapon in ("sword", "bow", "axe", "staff"):
            attack = create_attack(weapon, app.battle_screen.attack_view.arena)
            attack.update(0.1)
            attack.draw(app.viewport.canvas)
        if not resource_path("determination.ttf").is_file():
            raise RuntimeError("Fonte ausente")
        if len(list(resource_path("soundtrack").glob("*.mp3"))) != 4:
            raise RuntimeError("Trilhas ausentes")
        report.update(
            passed=True, sprites=sprites, patterns=patterns, weapons=4, ai_imports=True
        )
    except Exception as error:
        report["error_type"] = type(error).__name__
        report["error"] = str(error)
        report["traceback"] = traceback.format_exc()
    destination = Path(report_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0 if report["passed"] else 1
