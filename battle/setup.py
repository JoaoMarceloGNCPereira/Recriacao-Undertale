"""Itens iniciais para experimentar a mochila, usando os criadores já existentes."""
from Items import Backpack, ItemsCreator


def create_starting_backpack():
    creator = ItemsCreator()
    backpack = Backpack()
    backpack.addItem(creator.createPotion("healing", 10, 1, quantity=3))
    backpack.addItem(creator.createPotion("strength", 15, 1, quantity=2))
    backpack.addItem(creator.createPotion("defense", 15, 1, quantity=2))
    backpack.addItem(creator.createSword("Training Sword", 20, 0.85, 1,
                                        "Uma espada simples para treinar.", 12, 6))
    backpack.addItem(creator.createBow("Wooden Bow", 20, 0.60, 1,
                                      "Um arco de madeira.", 10, 5))
    backpack.addItem(creator.createMagicStaff("Old Staff", 25, 0.40, 1,
                                             "Um cajado antigo.", 14, 4))
    backpack.addItem(creator.createItem("Shiny Stone", 2, 1, 1, 1,
                                       "Uma pedra brilhante, sem uso em batalha.", quantity=4))
    return backpack
