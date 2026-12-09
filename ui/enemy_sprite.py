"""Carrega o sprite, remove margens vazias e preserva a proporção ao desenhar."""

import pygame
from app_paths import resource_path


class EnemySprite:
    """Carrega a figura e reutiliza versões escaladas sem distorção."""

    files = {"frog": "img.png", "skeleton": "img_1.png", "knight": "img_2.png"}

    def __init__(self, enemy_key):
        self.filename = self.files[enemy_key]
        self.image = None
        self.scaled_images = {}
        try:
            original = pygame.image.load(
                str(resource_path("assets/Images") / self.filename)
            )
        except (OSError, pygame.error):
            return  # Ausência de arte não impede jogar.
        image = pygame.Surface(original.get_size())
        image.fill((0, 0, 0))
        image.blit(original, (0, 0))
        if enemy_key == "skeleton":
            # Máscara em coordenadas da imagem original, antes de escalar.
            pygame.draw.rect(image, (0, 0, 0), (302, 340, 40, 34))
        background = pygame.mask.from_threshold(image, (0, 0, 0), (36, 36, 36, 255))
        background.invert()
        regions = background.get_bounding_rects()
        if regions:
            bounds = regions[0].unionall(regions[1:])
            self.image = image.subsurface(bounds).copy()

    def draw(self, surface, bounds):
        """Retorna a área real do desenho para o inspetor F3."""
        if self.image is None:
            pygame.draw.rect(surface, (80, 80, 80), bounds, 1)
            return pygame.Rect(bounds)
        width, height = self.image.get_size()
        scale = min(bounds.width / width, bounds.height / height)
        size = (max(1, round(width * scale)), max(1, round(height * scale)))
        if size not in self.scaled_images:
            # Escala sem suavização mantém o estilo pixelado.
            self.scaled_images[size] = pygame.transform.scale(self.image, size)
        rect = pygame.Rect((0, 0), size)
        rect.center = bounds.center
        surface.blit(self.scaled_images[size], rect)
        return rect
