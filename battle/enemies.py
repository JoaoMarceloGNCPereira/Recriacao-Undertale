"""Os três perfis reutilizam as classes de inimigo existentes."""

from models.entities import Frog, Knight, Skeleton

ENEMIES = {
    "frog": {"label": "SAPO", "factory": Frog, "surrender_hp_ratio": 0.25},
    "knight": {
        "label": "GEMEOS CAVALEIROS",
        "factory": Knight,
        "surrender_hp_ratio": 0.20,
    },
    "skeleton": {"label": "ESQUELETO", "factory": Skeleton, "surrender_hp_ratio": 0},
}
