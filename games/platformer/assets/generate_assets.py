"""Genera las imágenes originales de Brinco con primitivas de Pygame.

Por ahora, los cuatro mosaicos (P02-03); el personaje, el enemigo, la moneda y
la bandera se añaden en P02-05. Desde la raíz del repositorio::

    python games/platformer/assets/generate_assets.py
"""

from pathlib import Path

import pygame

HERE = Path(__file__).resolve().parent
SIZE = 32


def tile():
    return pygame.Surface((SIZE, SIZE), pygame.SRCALPHA)


def dirt():
    image = tile()
    image.fill((120, 78, 44))
    for x, y in ((5, 6), (20, 4), (12, 17), (26, 22), (4, 26), (17, 28)):
        pygame.draw.rect(image, (96, 60, 32), (x, y, 4, 3))
    return image


def grass():
    image = dirt()
    pygame.draw.rect(image, (70, 170, 70), (0, 0, SIZE, 9))
    for x in range(0, SIZE, 4):
        pygame.draw.rect(image, (50, 140, 55), (x, 9, 2, 2))
    pygame.draw.rect(image, (120, 210, 110), (0, 0, SIZE, 2))
    return image


def brick():
    image = tile()
    image.fill((90, 40, 30))
    for row in range(4):
        offset = 0 if row % 2 == 0 else 8
        for col in range(-1, 3):
            x = col * 16 + offset
            pygame.draw.rect(image, (180, 85, 55), (x + 1, row * 8 + 1, 14, 6))
    return image


def spikes():
    image = tile()
    for i in range(4):
        x = i * 8
        pygame.draw.polygon(image, (200, 205, 215), [(x, 31), (x + 4, 20), (x + 8, 31)])
        pygame.draw.line(image, (240, 245, 255), (x + 4, 20), (x + 2, 27))
    return image


if __name__ == "__main__":
    for name, make in (("grass", grass), ("dirt", dirt), ("brick", brick), ("spikes", spikes)):
        pygame.image.save(make(), str(HERE / f"{name}.png"))
    print("Imágenes generadas en", HERE)
