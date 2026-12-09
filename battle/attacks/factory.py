"""Escolha explícita do minijogo pelo tipo da arma equipada."""

from battle.attacks.sword_attack import SwordAttack
from battle.attacks.bow_attack import BowAttack
from battle.attacks.axe_attack import AxeAttack
from battle.attacks.staff_attack import StaffAttack


def create_attack(weapon_type, rect):
    """Seleciona o minijogo pelo tipo da arma; não calcula o dano."""
    attacks = {
        "sword": SwordAttack,
        "bow": BowAttack,
        "axe": AxeAttack,
        "staff": StaffAttack,
    }
    return attacks[weapon_type](rect)
