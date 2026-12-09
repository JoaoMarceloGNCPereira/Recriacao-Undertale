"""Transforma precisão em dano sem sorteio de acerto depois do minijogo."""


def calculate_attack_damage(accuracy, weapon, strength_bonus, target_bonus=0):
    """Acerto perfeito (95%+) ativa o multiplicador; zero significa erro."""
    if accuracy <= 0:
        return 0
    minimum = weapon.min_damage if weapon else 6
    maximum = weapon.max_damage if weapon else 12
    base = minimum + (maximum - minimum) * accuracy + strength_bonus
    multiplier = (weapon.damage_multiplier if weapon else 2) if accuracy >= 0.95 else 1
    return max(0, round(base * multiplier * (1 + target_bonus)))
