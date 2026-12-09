"""Cliente Gemini: cria o contexto, mantém histórico e extrai o score do diálogo."""

import re
import os
from app_paths import config_path


class EnemyChatClient:
    """Adaptador da API. Os métodos fazem rede e devem ser chamados fora do loop gráfico.

    A tag SCORE é uma avaliação do modelo, não uma contagem local de piadas.
    O cliente não desenha, não aplica dano e não declara vitória do jogador.
    """

    def __init__(self, enemy_name: str, personality: str, threshold: int):
        self.enemy_name = enemy_name
        self.threshold = threshold
        self.current_score = 0
        self.is_convinced = False

        try:
            from dotenv import load_dotenv
        except ImportError as error:
            raise RuntimeError(
                "Falta python-dotenv neste Python. Inicie pelo test_act.bat ou instale "
                "requirements.txt no interpretador selecionado pela IDE."
            ) from error
        load_dotenv(config_path(".env"), override=False)
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError(
                "Defina GEMINI_API_KEY nas variáveis de ambiente antes de iniciar uma batalha com IA."
            )

        try:
            from google import genai
            from google.genai import types
        except ImportError as error:
            raise RuntimeError(
                "Dependência ausente: execute 'python -m pip install -r requirements.txt'."
            ) from error

        self.client = genai.Client(
            api_key=api_key, http_options=types.HttpOptions(timeout=30000)
        )

        # System Prompt atualizado para considerar o HP e a personalidade frente ao perigo
        system_prompt = (
            f"Você é {enemy_name}, um monstro em uma batalha estilo Undertale."
            f" Sua personalidade e objetivos são: {personality}. "
            "O jogador está conversando com você usando o botão ACT para te convencer a parar de lutar. "
            "Responda em português, em até 90 palavras, sem formatação Markdown. "
            "A cada mensagem, você receberá a sua vida atual (HP). Regra de comportamento sobre o HP: "
            "- Se você for covarde/simples, quanto menos HP você tiver, mais amedrontado você fica, facilitando seu convencimento. "
            "- Se você for sanguinário, orgulhoso ou malvado, quanto menos HP você tiver, mais furioso ou desesperado você fica, tornando-se MAIS DIFÍCIL de convencer (exigindo argumentos muito mais fortes). "
            "A cada resposta, avalie internamente o quão convencido você está de 0 a 100%. "
            "Você DEVE começar obrigatoriamente a sua resposta com uma tag no formato exato: [SCORE: X], onde X é o número de 0 a 100. "
            f"Se o score atingir ou passar de {threshold}%, ceda e declare explicitamente que desistiu da luta."
        )

        self.chat = self.client.chats.create(
            model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.8,
            ),
        )

    def send_message(self, player_input: str, current_hp: int, max_hp: int):
        """Envia a fala do jogador junto com o status de HP atual."""
        if self.is_convinced:
            return (
                f"{self.enemy_name} já desistiu da luta e não quer mais conversar.",
                self.current_score,
                True,
            )

        # Constrói um contexto dinâmico informando o HP atual para a IA
        hp_context = (
            f"[STATUS DE BATALHA - Meu HP: {current_hp}/{max_hp}]"
            f" Jogador disse: {player_input}"
        )

        response = self.chat.send_message(hp_context)
        response_text = (response.text or "").strip()
        if not response_text:
            raise RuntimeError("A IA retornou uma resposta vazia. Tente novamente.")

        score_match = re.search(r"\[SCORE:\s*(\d+)\]", response_text)
        if score_match:
            self.current_score = max(0, min(100, int(score_match.group(1))))
            clean_text = re.sub(r"\[SCORE:\s*\d+\]", "", response_text).strip()
        else:
            clean_text = response_text

        if self.current_score >= self.threshold:
            self.is_convinced = True

        return clean_text, self.current_score, self.is_convinced
