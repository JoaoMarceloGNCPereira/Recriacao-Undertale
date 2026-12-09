# entidades.py
from AI_Chat import EnemyAIChat


class Player:

  def __init__(self, x, y, currentHp, maxHp):
    self.x = x
    self.y = y
    self.maxHp = maxHp
    self.currentHp = currentHp
    self.strength_bonus = 0
    self.defense_bonus = 0

class Enemy:

  def __init__(self, name: str, maxHp, personality: str, threshold: int):
    self.name = name
    self.maxHp = maxHp
    self.currentHp = maxHp
    # Inicializa o cérebro de IA do inimigo
    self.ai_chat = EnemyAIChat(name, personality, threshold)

  def attack(self):
    pass

  def try_to_convince(self, player_message: str, current_hp=None, max_hp=None):
    """Metodo chamado quando o jogador usa o ACT e digita algo."""
    dialogue, score, convinced = self.ai_chat.send_message(
        player_message,
        self.currentHp if current_hp is None else current_hp,
        self.maxHp if max_hp is None else max_hp,
    )
    return dialogue, score, convinced


class Frog(Enemy):
  NAME = "Froggit"

  def __init__(self):
    super().__init__(
        name=self.NAME,
        maxHp=100,
        personality=(
            "Você é um sapo assustado e simples. Você só quer pular por aí,"
            " mas foi mandado para lutar. Você é muito fácil de convencer com"
            " elogios ou comida de inseto."
        ),
        threshold=30,  # 30% já basta para ele desistir
    )


class Skeleton(Enemy):
  NAME = "Skeleton Mage"

  def __init__(self):
    super().__init__(
        name=self.NAME,
        maxHp=120,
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
  NAME = "Royal Knight"

  def __init__(self):
    super().__init__(
        name=self.NAME,
        maxHp=180,
        personality=(
            "Você é um cavaleiro estrito e honrado da guarda real. Você leva seu"
            " dever muito a sério e é extremamente cético. É muito difícil te"
            " convencer."
        ),
        threshold=70,  # Exige argumentos sólidos ou honrosos
    )
