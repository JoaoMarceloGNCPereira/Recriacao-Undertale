"""Itens iniciais para experimentar a mochila, usando os criadores já existentes."""

from models.items import Backpack, ItemFactory


def create_starting_backpack():
    """Cria uma mochila nova com os presets da demonstração."""
    creator = ItemFactory()
    backpack = Backpack()
    backpack.add_item(creator.create_potion("healing", 10, 1, quantity=3))
    backpack.add_item(creator.create_potion("strength", 15, 1, quantity=2))
    backpack.add_item(creator.create_potion("defense", 15, 1, quantity=2))
    backpack.add_item(
        creator.create_sword(
            "Training Sword", 20, 0.85, 1, "Uma espada simples para treinar.", 12, 6
        )
    )
    backpack.add_item(
        creator.create_bow("Wooden Bow", 20, 0.60, 1, "Um arco de madeira.", 10, 5)
    )
    backpack.add_item(
        creator.create_magic_staff("Old Staff", 25, 0.40, 1, "Um cajado antigo.", 14, 4)
    )
    backpack.add_item(
        creator.create_axe(
            "Training Axe", 25, 0.80, 1, "Antecipe o alvo e lance.", 16, 5
        )
    )
    backpack.add_item(
        creator.create_item(
            "Shiny Stone",
            2,
            1,
            1,
            1,
            "Uma pedra brilhante, sem uso em batalha.",
            quantity=4,
        )
    )
    return backpack
