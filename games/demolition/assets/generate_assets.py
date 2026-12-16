"""Genera los tres PNG originales de Derribo.

Ejecuta desde la raíz del repositorio::

    python -m games.demolition.assets.generate_assets
"""

from __future__ import annotations

from pathlib import Path

import pygame

HERE = Path(__file__).resolve().parent


def box() -> pygame.Surface:
    """Caja de madera de 40×40: tablas y una cruz."""
    image = pygame.Surface((40, 40), pygame.SRCALPHA)
    image.fill((176, 112, 58))
    for y in (13, 26):
        pygame.draw.line(image, (138, 82, 38), (0, y), (39, y), 2)
    pygame.draw.line(image, (120, 70, 32), (3, 3), (36, 36), 4)
    pygame.draw.line(image, (120, 70, 32), (36, 3), (3, 36), 4)
    pygame.draw.rect(image, (92, 52, 22), image.get_rect(), 3)
    return image


def target() -> pygame.Surface:
    """Diana redonda de 36×36: una gota verde con ojos."""
    image = pygame.Surface((36, 36), pygame.SRCALPHA)
    pygame.draw.circle(image, (40, 120, 60), (18, 18), 18)
    pygame.draw.circle(image, (90, 210, 100), (18, 18), 15)
    pygame.draw.circle(image, (160, 240, 160), (13, 11), 4)
    for x in (12, 24):
        pygame.draw.circle(image, (250, 250, 250), (x, 19), 5)
        pygame.draw.circle(image, (20, 30, 25), (x + 1, 20), 2)
    return image


def ball() -> pygame.Surface:
    """Piedra de 28×28 para la honda."""
    image = pygame.Surface((28, 28), pygame.SRCALPHA)
    pygame.draw.circle(image, (70, 72, 84), (14, 14), 14)
    pygame.draw.circle(image, (130, 134, 150), (14, 14), 11)
    pygame.draw.circle(image, (185, 190, 205), (10, 9), 4)
    pygame.draw.line(image, (90, 92, 104), (15, 16), (21, 20), 2)
    return image


def main() -> None:
    for name, image in {"box.png": box(), "target.png": target(), "ball.png": ball()}.items():
        destination = HERE / name
        pygame.image.save(image, str(destination))
        print(f"Escrito {destination}")


if __name__ == "__main__":
    main()
