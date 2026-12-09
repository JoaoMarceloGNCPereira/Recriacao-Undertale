"""Os três perfis reutilizam as classes de inimigo existentes."""

from models.entities import Frog, Knight, Skeleton

ENEMIES = {
    "frog": {"label": "SAPO", "factory": Frog},
    "knight": {"label": "CAVALEIRO", "factory": Knight},
    "skeleton": {"label": "ESQUELETO", "factory": Skeleton},
}
