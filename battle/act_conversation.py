"""Uma chamada por vez em background. Somente o loop principal altera a tela."""

import os
from queue import Empty, Queue
from threading import Thread

from models.entities import Frog


class ActConversation:
    """Uma requisição por vez. A fila entrega dados, nunca callbacks de interface.

    Cada batalha possui uma instância própria. Assim uma resposta atrasada não
    pode alterar outro encontro criado depois. busy só é liberado ao recolher
    o resultado no loop principal.
    """

    def __init__(self, enemy_factory=Frog, enemy=None):
        self.enemy_factory = enemy_factory
        self.enemy = enemy
        self.busy = False
        self._results = Queue()

    def send_message(self, message, current_hp=None, max_hp=None):
        """Retorna False para mensagem vazia ou requisição ainda em andamento."""
        if self.busy or not message.strip():
            return False
        self.busy = True
        self._worker = Thread(
            target=self._request_enemy_response,
            args=(message, current_hp, max_hp),
            daemon=True,
        )
        self._worker.start()
        return True

    def _request_enemy_response(self, message, current_hp, max_hp):
        """Executa a chamada bloqueante na thread e entrega dados pela fila."""
        try:
            # Criar a IA só no primeiro envio permite abrir o jogo sem chave/rede.
            if self.enemy is None:
                self.enemy = self.enemy_factory()
            # HP é uma fotografia do envio; a thread não altera a vida da batalha.
            if current_hp is None:
                dialogue, score, convinced = self.enemy.try_to_convince(message)
            else:
                dialogue, score, convinced = self.enemy.try_to_convince(
                    message, current_hp, max_hp
                )
            result = {
                "dialogue": dialogue,
                "score": score,
                "convinced": convinced,
                "error": False,
            }
        except Exception as error:
            detail = str(error)
            key = os.getenv("GEMINI_API_KEY")
            if key:
                detail = detail.replace(key, "[CHAVE OCULTA]")
            result = {
                "dialogue": "Nao foi possivel obter a resposta. Verifique a conexao e "
                "GEMINI_API_KEY no .env.\n"
                + type(error).__name__
                + ": "
                + detail[:300],
                "score": None,
                "convinced": False,
                "error": True,
            }
        self._results.put(result)

    def get_completed_response(self):
        """Retorna o resultado pronto ou None imediatamente, sem bloquear."""
        try:
            result = self._results.get_nowait()
        except Empty:
            return None
        self.busy = False
        return result
