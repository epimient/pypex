"""Genera los cuatro PNG originales de Polvareda.

Ejecuta desde la raíz del repositorio::

    python -m games.motocross.assets.generate_assets

Se dibujan cuatro veces más grandes y se reducen, para que los bordes queden
suaves. El resultado es siempre el mismo.
"""

from __future__ import annotations

import math
from pathlib import Path

import pygame

HERE = Path(__file__).resolve().parent
BIG = 4
SIDE = 96  # body y rider: el centro de la imagen es el del chasis


def canvas(size: int) -> pygame.Surface:
    return pygame.Surface((size * BIG, size * BIG), pygame.SRCALPHA)


def small(image: pygame.Surface) -> pygame.Surface:
    return pygame.transform.smoothscale(image, (image.get_width() // BIG, image.get_height() // BIG))


def shape(image, color, points) -> None:
    """Polígono con los puntos medidos desde el centro de la imagen."""
    half = image.get_width() / 2
    pygame.draw.polygon(image, color, [(half + x * BIG, half + y * BIG) for x, y in points])


def disc(image, color, x, y, radius) -> None:
    half = image.get_width() / 2
    pygame.draw.circle(image, color, (half + x * BIG, half + y * BIG), radius * BIG)


def body() -> pygame.Surface:
    """Carrocería en blancos y grises: el juego le da el color de cada moto."""
    image = canvas(SIDE)
    shape(image, (255, 255, 255), [(-40, -14), (-20, -9), (-4, -9), (4, -14), (18, -13), (25, -4), (12, 3), (-18, 2)])
    shape(image, (200, 200, 200), [(-18, 2), (12, 3), (25, -4), (14, -5), (-16, -4)])
    shape(image, (255, 255, 255), [(20, 2), (46, 4), (44, 0), (24, -4)])
    return small(image)


def rider() -> pygame.Surface:
    """Piloto agachado, motor, asiento y manillar."""
    image = canvas(SIDE)
    shape(image, (62, 62, 72), [(-12, 2), (12, 3), (9, 13), (-9, 13)])
    disc(image, (104, 104, 118), 0, 8, 5)
    shape(image, (150, 150, 162), [(-38, 6), (-12, 9), (-12, 12), (-38, 10)])
    shape(image, (34, 34, 42), [(-30, -13), (-4, -10), (-4, -7), (-28, -9)])
    shape(image, (92, 92, 106), [(16, -13), (20, -13), (14, -25), (10, -24)])
    shape(image, (44, 50, 78), [(-16, -12), (-8, -15), (4, -4), (6, 8), (0, 8), (-3, -1)])
    shape(image, (230, 226, 214), [(-17, -12), (-7, -10), (4, -28), (-4, -34), (-12, -26)])
    shape(image, (206, 202, 190), [(0, -29), (4, -25), (14, -22), (13, -26)])
    disc(image, (246, 246, 250), 4, -38, 8)
    shape(image, (40, 60, 92), [(5, -42), (12, -40), (12, -35), (6, -35)])
    return small(image)


def wheel() -> pygame.Surface:
    """Rueda de tacos de 32×32."""
    image = canvas(32)
    for i in range(18):
        angle = i * math.tau / 18
        disc(image, (30, 28, 32), math.cos(angle) * 14, math.sin(angle) * 14, 2)
    disc(image, (44, 42, 48), 0, 0, 14)
    disc(image, (150, 150, 160), 0, 0, 10)
    disc(image, (70, 68, 78), 0, 0, 8.5)
    for i in range(6):
        angle = i * math.tau / 6
        end = (16 * BIG + math.cos(angle) * 9 * BIG, 16 * BIG + math.sin(angle) * 9 * BIG)
        pygame.draw.line(image, (190, 190, 200), (16 * BIG, 16 * BIG), end, BIG)
    disc(image, (210, 210, 220), 0, 0, 3)
    return small(image)


def sun() -> pygame.Surface:
    """Sol blanco de 180×180 con un velo alrededor."""
    image = canvas(180)
    for radius in range(88, 52, -4):
        pygame.draw.circle(image, (255, 255, 255, (92 - radius) * 2), (90 * BIG, 90 * BIG), radius * BIG)
    disc(image, (255, 255, 255), 0, 0, 50)
    return small(image)


def main() -> None:
    for draw in (body, rider, wheel, sun):
        destination = HERE / f"{draw.__name__}.png"
        pygame.image.save(draw(), str(destination))
        print(f"Escrito {destination}")


if __name__ == "__main__":
    main()
