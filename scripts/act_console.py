"""Conversa interativa ou uma única mensagem de teste real ao Gemini."""

import argparse
import os
import sys
from pathlib import Path

# O script pode ser chamado de outra pasta, sem depender do diretório atual.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from models.entities import Knight


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--message", help="Envia uma mensagem e encerra o teste.")
    args = parser.parse_args()
    try:
        enemy = Knight()
        print(f"Batalha iniciada contra: {enemy.name}!")
        print(f"Meta de convencimento: {enemy.chat_client.threshold}%\n")
        while not enemy.chat_client.is_convinced:
            message = (
                args.message
                if args.message is not None
                else input("Voce (ACT), /sair para encerrar: ")
            )
            if message.strip().lower() == "/sair":
                break
            if not message.strip():
                if args.message is not None:
                    raise ValueError("Digite uma mensagem nao vazia.")
                continue
            dialogue, score, convinced = enemy.try_to_convince(message)
            print(f"\n[{enemy.name}]: {dialogue}")
            print(f"-> Progresso de convencimento: {score}%\n")
            if convinced:
                print(f"Vitoria pacifica! {enemy.name} desistiu da luta.")
            if args.message is not None:
                break
    except (EOFError, KeyboardInterrupt):
        print("\nConversa encerrada.")
    except Exception as error:
        detail = str(error)
        key = os.getenv("GEMINI_API_KEY")
        if key:
            detail = detail.replace(key, "[CHAVE OCULTA]")
        print(f"Falha no ACT ({type(error).__name__}): {detail}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
