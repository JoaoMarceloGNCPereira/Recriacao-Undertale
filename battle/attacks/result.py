"""Precisão produzida pelo minijogo; o controlador transforma isso em dano."""

from dataclasses import dataclass


@dataclass(frozen=True)
class AttackResult:
    """Cada disparo vale de 0 (erro) a 1 (centro). Cajado possui três entradas."""

    scores: tuple[float, ...]
    target_hits: tuple[int | None, ...] = ()

    @property
    def accuracy(self):
        """Média das pontuações, incluindo erros como zero."""
        return sum(self.scores) / len(self.scores)

    @property
    def distinct_targets(self):
        """Repetir o mesmo alvo não aumenta a quantidade de alvos diferentes."""
        return len({target for target in self.target_hits if target is not None})

    @property
    def target_bonus(self):
        """Dois alvos dão +10%; três dão +20%."""
        return max(0, self.distinct_targets - 1) * 0.1
