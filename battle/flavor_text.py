"""Reações locais aos acontecimentos: mudam o texto, nunca o dano ou a IA."""

import random

REACTIONS = {
    "frog": {
        "hit": (
            "Froggit infla as bochechas, indignado com o golpe.",
            "Froggit solta um coaxar de protesto.",
            "Froggit encara sua arma e engole em seco.",
        ),
        "miss": (
            "Froggit comemora cedo demais e quase tropeca.",
            "Froggit finge que desviou por pura habilidade.",
            "Froggit deixa escapar um coaxar de alivio.",
        ),
        "hurt": (
            "Froggit tenta parecer feroz, mas suas pernas tremem.",
            "Froggit percebe que a luta ficou seria.",
            "Froggit olha discretamente para a saida.",
        ),
        "flawless": (
            "Nenhum arranhao! Froggit bate uma pata, frustrado.",
            "Voce desviou de tudo. Froggit reclama com a gravidade.",
            "Froggit encara as gotas que erraram voce.",
        ),
        "streak": (
            "Outra defesa perfeita. Froggit exige uma revanche da revanche!",
            "Froggit protesta: isso ja esta ficando pessoal!",
            "Froggit ensaia um coaxar ameacador. Sai um soluco.",
        ),
        "damage_taken": (
            "Froggit acertou voce e recuperou um pouco da coragem.",
            "Froggit comemora o acerto com um pequeno salto.",
            "Froggit parece surpreso por ter acertado.",
        ),
    },
    "knight": {
        "hit": (
            "Os gemeos erguem as espadas: esse golpe nao ficara sem resposta.",
            "Um gemeo culpa a guarda do outro. O outro culpa o polimento.",
            "Os cavaleiros recompõem a postura, visivelmente irritados.",
        ),
        "miss": (
            "Os gemeos discordam sobre quem fez voce errar.",
            "Um gemeo declara o erro antirregulamentar. O outro pede o artigo.",
            "Os gemeos saúdam seu erro em ordens diferentes.",
        ),
        "hurt": (
            "Os gemeos se apoiam, mas nenhum admite precisar de ajuda.",
            "As armaduras estao marcadas. A determinacao continua intacta.",
            "Os gemeos concordam que doeu. Discordam de qual lado.",
        ),
        "flawless": (
            "Voce desviou de tudo. Os gemeos culpam a contagem dos passos.",
            "Os gemeos exigem saber quem autorizou tanta esquiva.",
            "Nenhum acerto. Os gemeos discutem quem deveria ter ido primeiro.",
        ),
        "streak": (
            "Outra defesa perfeita! Os gemeos exigem uma auditoria das esquivas.",
            "Os gemeos concordam que estao furiosos. Discordam de quem esta mais.",
            "Os gemeos prometem coordenacao total. Comecam por discutir o plano.",
        ),
        "damage_taken": (
            "Os gemeos reivindicam o mesmo acerto ao mesmo tempo.",
            "Um gemeo comemora; o outro corrige sua saudacao.",
            "Os gemeos recuperam a confianca e acertam a postura.",
        ),
    },
    "skeleton": {
        "hit": (
            "O arquimago aperta o cajado. Voce acaba de testar sua paciencia.",
            "O sorriso do esqueleto fica um pouco menos amigavel.",
            "O mago registra seu golpe como uma grave ofensa ossea.",
        ),
        "miss": (
            "O mago pergunta se voce estava mirando em outra dimensao.",
            "O esqueleto ri: essa tentativa foi de morrer... de vergonha.",
            "O arquimago oferece aulas de pontaria. O preco e humilhante.",
        ),
        "hurt": (
            "A magia do antigo soberano crepita. Ele se recusa a recuar.",
            "O esqueleto perde a paciencia, mas conserva todos os trocadilhos.",
            "O mago promete uma resposta de arrepiar os ossos.",
        ),
        "flawless": (
            "Voce desviou de tudo. O arquimago acusa suas pernas de feiticaria.",
            "O mago observa a defesa perfeita com um sorriso rigido.",
            "Nenhum acerto. O esqueleto diz que so estava aquecendo os ossos.",
        ),
        "streak": (
            "Outra defesa perfeita. O antigo soberano nao esta achando graca.",
            "O arquimago promete aposentar sua sorte no necroterio.",
            "O esqueleto range os dentes. Finalmente, uma piada que ele nao gostou.",
        ),
        "damage_taken": (
            "O arquimago faz uma reverencia: ainda conhece alguns truques.",
            "O esqueleto diz que o acerto foi calculado ha seculos.",
            "O mago sorri: parece que sua magia ainda tem corpo.",
        ),
    },
}


class BattleFlavor:
    """Mantém as reações estáveis enquanto o menu está aberto.

    Sorteios só acontecem ao resolver ações. Leituras e desenhos não trocam frases.
    Cada categoria evita repetir imediatamente a frase anterior.
    """

    def __init__(self, enemy_key, random_source=None):
        self.reactions = REACTIONS[enemy_key]
        self.random = random_source or random.Random()
        self.previous = {}
        self.attack_line = None
        self.defense_line = None
        self.flawless_streak = 0

    def _choose(self, event):
        """Escolhe uma variante diferente da última usada na mesma categoria."""
        options = [
            line for line in self.reactions[event] if line != self.previous.get(event)
        ]
        line = self.random.choice(options)
        self.previous[event] = line
        return line

    def record_attack(self, damage, health_ratio):
        """Distingue erro, golpe comum e inimigo ferido; não modifica atributos."""
        event = "miss" if damage == 0 else ("hurt" if health_ratio <= 0.4 else "hit")
        self.attack_line = self._choose(event)
        self.defense_line = None

    def record_defense(self, hits):
        """Defesas perfeitas consecutivas intensificam a reação do inimigo."""
        self.flawless_streak = self.flawless_streak + 1 if hits == 0 else 0
        event = (
            "damage_taken"
            if hits
            else ("streak" if self.flawless_streak >= 2 else "flawless")
        )
        self.defense_line = self._choose(event)

    def menu_lines(self, enemy_name, plural=False):
        """Apresenta ação e defesa recentes; a apresentação inicial permanece simples."""
        lines = [f"* {line}" for line in (self.attack_line, self.defense_line) if line]
        if not lines:
            lines.append(f"* {enemy_name} {'observam' if plural else 'observa'} voce.")
        if len(lines) == 1:
            lines.append("* Escolha uma acao.")
        return tuple(lines)
