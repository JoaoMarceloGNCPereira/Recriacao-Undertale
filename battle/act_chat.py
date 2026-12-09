"""Uma chamada por vez em background. Somente o loop principal altera a tela."""
import os
from queue import Empty, Queue
from threading import Thread

from Entities import Frog


class ActChat:
    def __init__(self, enemy_factory=Frog):
        self.enemy_factory = enemy_factory
        self.enemy = None
        self.busy = False
        self._results = Queue()

    def send(self, message):
        if self.busy or not message.strip():
            return False
        self.busy = True
        self._worker = Thread(target=self._request, args=(message,), daemon=True)
        self._worker.start()
        return True

    def _request(self, message):
        try:
            # Criar a IA só no primeiro envio permite abrir o jogo sem chave/rede.
            if self.enemy is None:
                self.enemy = self.enemy_factory()
            dialogue, score, convinced = self.enemy.try_to_convince(message)
            result = {"dialogue": dialogue, "score": score, "convinced": convinced, "error": False}
        except Exception as error:
            detail = str(error)
            key = os.getenv("GEMINI_API_KEY")
            if key:
                detail = detail.replace(key, "[CHAVE OCULTA]")
            result = {
                "dialogue": "Nao foi possivel obter a resposta. Verifique a conexao e "
                            "GEMINI_API_KEY no .env.\n" + type(error).__name__ + ": " + detail[:300],
                "score": None, "convinced": False, "error": True,
            }
        self._results.put(result)

    def poll(self):
        try:
            result = self._results.get_nowait()
        except Empty:
            return None
        self.busy = False
        return result
