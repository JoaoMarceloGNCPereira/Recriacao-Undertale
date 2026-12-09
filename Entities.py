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
            "túmulos e necrotérios, sem descrições gráficas. Suas piadas demonstram confiança: "
            "rir, elogiar sua magia ou pedir paz de modo genérico não faz você recuar. "
            "Você luta por convicção e considera seu dever impedir que o mundo volte ao caos. "
            "É muito difícil convencê-lo. Argumentos superficiais merecem score entre 0 e 20; "
            "não some pontos automaticamente por insistência ou bajulação. Só aceite parar "
            "diante de argumentos concretos e coerentes que mostrem como a paz pode proteger "
            "o mundo e seu legado melhor do que esta luta. Essa decisão é uma escolha digna "
            "de um soberano, não medo ou submissão. Não é impossível chegar a um acordo, "
            "mas ele precisa ser conquistado. Com pouco HP, mantenha a firmeza e exija "
            "argumentos ainda mais fortes; não implore por misericórdia."
        ),
        threshold=85,  # O antigo soberano exige um argumento realmente convincente.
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
