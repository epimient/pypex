"""Genera los seis PNG originales de Invasores de PyPex.

Ejecuta desde la raíz del repositorio::

    python -m games.invaders.assets.generate_assets
"""

from __future__ import annotations

from pathlib import Path

import pygame

HERE = Path(__file__).resolve().parent


def player() -> pygame.Surface:
    image = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.polygon(image, (40, 210, 230), [(16, 1), (30, 27), (16, 22), (2, 27)])
    pygame.draw.polygon(image, (10, 90, 150), [(16, 7), (23, 24), (16, 19), (9, 24)])
    pygame.draw.circle(image, (230, 250, 255), (16, 15), 4)
    pygame.draw.rect(image, (250, 160, 60), (6, 26, 5, 5))
    pygame.draw.rect(image, (250, 160, 60), (21, 26, 5, 5))
    return image


def enemy(color: tuple[int, int, int], variant: int) -> pygame.Surface:
    image = pygame.Surface((24, 24), pygame.SRCALPHA)
    pygame.draw.rect(image, color, (3, 6, 18, 13), border_radius=4)
    pygame.draw.rect(image, color, (1, 12, 22, 5), border_radius=2)
    pygame.draw.rect(image, (18, 20, 37), (7, 10, 3, 4))
    pygame.draw.rect(image, (18, 20, 37), (14, 10, 3, 4))
    if variant == 0:
        pygame.draw.polygon(image, color, [(5, 7), (2, 2), (9, 6)])
        pygame.draw.polygon(image, color, [(19, 7), (22, 2), (15, 6)])
    elif variant == 1:
        pygame.draw.rect(image, color, (4, 19, 4, 4))
        pygame.draw.rect(image, color, (16, 19, 4, 4))
    else:
        pygame.draw.rect(image, color, (2, 19, 5, 3))
        pygame.draw.rect(image, color, (17, 19, 5, 3))
    return image


def bullet(size: tuple[int, int], color: tuple[int, int, int]) -> pygame.Surface:
    image = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.rect(image, color, image.get_rect(), border_radius=2)
    return image


def main() -> None:
    images = {
        "player.png": player(),
        "enemy_top.png": enemy((250, 110, 190), 0),
        "enemy_mid.png": enemy((150, 120, 250), 1),
        "enemy_bottom.png": enemy((240, 180, 75), 2),
        "bullet_player.png": bullet((4, 12), (70, 245, 255)),
        "bullet_enemy.png": bullet((6, 10), (255, 105, 95)),
    }
    for name, image in images.items():
        destination = HERE / name
        pygame.image.save(image, str(destination))
        print(f"Escrito {destination}")


if __name__ == "__main__":
    main()
