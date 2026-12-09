"""Valida respostas da API sem abrir conexão ou usar uma chave."""

import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ai.enemy_chat import EnemyChatClient


class AIChatTests(unittest.TestCase):
    def make_chat(self, response):
        # Ignora somente a criação do cliente externo; testa o processamento real.
        chat = EnemyChatClient.__new__(EnemyChatClient)
        chat.enemy_name = "Froggit"
        chat.current_score = 0
        chat.threshold = 30
        chat.is_convinced = False
        chat.chat = SimpleNamespace(
            send_message=lambda message: SimpleNamespace(text=response)
        )
        return chat

    def test_score_tag_is_removed_and_score_is_limited(self):
        chat = self.make_chat("[SCORE: 150] Vamos parar de lutar.")
        dialogue, score, convinced = chat.send_message("Ola", 80, 100)
        self.assertEqual(dialogue, "Vamos parar de lutar.")
        self.assertEqual(score, 100)
        self.assertTrue(convinced)
        self.assertEqual(len(chat.send_message("Ola de novo", 80, 100)), 3)

    def test_empty_response_becomes_a_clear_error(self):
        chat = self.make_chat(None)
        with self.assertRaisesRegex(RuntimeError, "resposta vazia"):
            chat.send_message("Ola", 80, 100)


if __name__ == "__main__":
    unittest.main()
