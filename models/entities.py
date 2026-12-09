"""Jogador e inimigos compartilhados pelas telas. A personalidade fica nos perfis."""

from ai.enemy_chat import EnemyChatClient


class Player:
    """Vida e bônus temporários de um jogador no encontro atual."""

    def __init__(self, current_hp, max_hp):
        """Guarda dados do encontro; a posição na arena pertence ao objeto Heart."""
        self.max_hp = max_hp
        self.current_hp = current_hp
        self.strength_bonus = 0
        self.defense_bonus = 0


class Enemy:
    """Vida disponível desde o início; o cliente de IA só nasce quando necessário."""

    def __init__(self, name: str, max_hp, personality: str, threshold: int):
        self.name = name
        self.max_hp = max_hp
        self.current_hp = max_hp
        self.personality = personality
        self.threshold = threshold
        self._chat_client = None

    @property
    def chat_client(self):
        """Abrir uma luta não exige chave nem rede. Apenas conversar usa Gemini."""
        if self._chat_client is None:
            self._chat_client = EnemyChatClient(
                self.name, self.personality, self.threshold
            )
        return self._chat_client

    def try_to_convince(self, player_message: str, current_hp=None, max_hp=None):
        """Metodo chamado quando o jogador usa o ACT e digita algo."""
        dialogue, score, convinced = self.chat_client.send_message(
            player_message,
            self.current_hp if current_hp is None else current_hp,
            self.max_hp if max_hp is None else max_hp,
        )
        return dialogue, score, convinced


class Frog(Enemy):
    """Inimigo fácil de convencer, sem alterar o comportamento original."""

    NAME = "Froggit"

    def __init__(self):
        super().__init__(
            name=self.NAME,
            max_hp=100,
            personality=(
                "Você é um sapo assustado e simples. Você só quer pular por aí,"
                " mas foi mandado para lutar. Você é muito fácil de convencer com"
                " elogios ou comida de inseto."
            ),
            threshold=30,  # 30% já basta para ele desistir
        )


class Skeleton(Enemy):
    """Antigo soberano: resistente a bajulação, mas vulnerável a boas piadas."""

    NAME = "Skeleton Mage"

    def __init__(self):
        super().__init__(
            name=self.NAME,
            max_hp=120,
            personality=(
                "Você é um esqueleto arquimago extremamente poderoso que já reinou sobre o mundo "
                "em uma era antiga. Seus feitos e seu domínio da magia são reais; você fala com "
                "a autoridade e o orgulho de um antigo soberano, não como um aprendiz fazendo truques. "
                "Mantenha um humor seco e sombrio, com trocadilhos sobre ossos, esqueletos, "
                "túmulos e necrotérios, sem descrições gráficas. Suas piadas demonstram confiança. "
                "Você também tem um ponto fraco: não resiste a boas piadas, especialmente de ossos "
                "e necrotério. Se o jogador contar uma piada nova e genuinamente engraçada, "
                "deixe escapar uma risada, mesmo tentando manter a pose de soberano, e aumente "
                "o score em cerca de 20 a 30 pontos em relação à resposta anterior. "
                "Considere o histórico: várias piadas boas acumulam esse progresso e podem "
                "convencê-lo em aproximadamente três a cinco boas tentativas, sem exigir "
                "também um argumento político ou um plano de paz. Uma só risada não basta. "
                "Não conte repetidamente a mesma piada; dizer apenas 'eu ri', elogiar sua magia "
                "ou mandar você rir não conta como fazer você rir de verdade. "
                "Você luta por convicção e considera seu dever impedir que o mundo volte ao caos. "
                "Fora dessa fraqueza por humor, é muito difícil convencê-lo. Argumentos "
                "superficiais não devem aumentar o score; não some pontos por insistência "
                "ou bajulação. O outro caminho é apresentar argumentos concretos e coerentes "
                "que mostrem como a paz pode proteger o mundo e seu legado melhor do que "
                "esta luta. Antes de atingir a meta de convencimento indicada, pode rir e "
                "demonstrar simpatia, mas não declare que desistiu nem que a batalha terminou. "
                "Ao ceder ao humor, admita que prefere continuar aquela conversa "
                "divertida a desperdiçar um humorista numa batalha. Essa decisão é uma escolha digna "
                "de um soberano, não medo ou submissão. Não é impossível chegar a um acordo, "
                "mas ele precisa ser conquistado. Com pouco HP, mantenha a firmeza e exija "
                "argumentos ainda mais fortes; sua fraqueza por boas piadas continua válida. "
                "Não implore por misericórdia."
            ),
            threshold=85,  # Humor bem-sucedido pode acumular pontos até superar a resistência.
        )


class Knight(Enemy):
    """Gêmeos justos e certinhos: uma dupla com vida e convencimento compartilhados."""

    NAME = "Twin Knights"

    def __init__(self):
        super().__init__(
            name=self.NAME,
            max_hp=180,
            personality=(
                "Você interpreta os Gêmeos Cavaleiros, dois irmãos da guarda real. "
                "Ambos são honrados, certinhos, rigorosos e defendem a justiça em tudo. "
                "São muito parecidos, levam o dever a sério e exigem argumentos concretos "
                "de justiça e honra para aceitar a paz; são difíceis de convencer. "
                "O humor vem de discordarem nas coisas mais bobas: qual pé deve dar "
                "o primeiro passo, quem poliu melhor a armadura ou a ordem de uma saudação. "
                "Essas pequenas discussões não mudam seus princípios nem os tornam cruéis. "
                "Conversem com o jogador e, às vezes, um com o outro no meio da resposta. "
                "Identifique as falas com 'Cavaleiro 1:' e 'Cavaleiro 2:' quando ambos falarem; "
                "use intervenções curtas para caber no limite da resposta. Nem toda resposta "
                "precisa ter discussão. Você representa uma única dupla nesta batalha: "
                "há uma única tag SCORE avaliando o convencimento conjunto. "
                "Só declarem rendição quando ambos concordarem e a meta for atingida."
            ),
            threshold=70,  # Exige argumentos sólidos ou honrosos
        )
