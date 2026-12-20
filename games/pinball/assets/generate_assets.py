"""Genera los PNG originales de Luciérnaga.

Ejecuta desde la raíz del repositorio::

    python -m games.pinball.assets.generate_assets

Cada imagen se dibuja cuatro veces más grande y se reduce, para que los
bordes queden suaves. El resultado es siempre el mismo.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

import pygame

HERE = Path(__file__).resolve().parent
BIG = 4


def canvas(width: int, height: int) -> pygame.Surface:
    return pygame.Surface((width * BIG, height * BIG), pygame.SRCALPHA)


def small(image: pygame.Surface) -> pygame.Surface:
    return pygame.transform.smoothscale(image, (image.get_width() // BIG, image.get_height() // BIG))


def blade(image, rng, x, y, length, color) -> None:
    """Una brizna de hierba que se curva."""
    lean = rng.uniform(-0.5, 0.5)
    points = [(x + lean * length * t * t, y - length * t) for t in (0, 0.25, 0.5, 0.75, 1)]
    for i, (start, end) in enumerate(zip(points, points[1:])):
        pygame.draw.line(image, color, start, end, (5 - i) * BIG // 2)


def garden() -> pygame.Surface:
    """Fondo de 540×720: noche, luna velada y matas de hierba."""
    rng = random.Random(7)
    image = canvas(540, 720)
    width, height = image.get_size()
    for y in range(height):
        t = y / height
        pygame.draw.line(image, (round(10 + 6 * t), round(20 + 20 * t), round(38 - 8 * t)), (0, y), (width, y))
    for radius in range(120, 60, -4):  # la luna, con su velo
        shade = (120 - radius) // 4
        pygame.draw.circle(image, (16 + shade, 28 + shade, 44 + shade), (390 * BIG, 130 * BIG), radius * BIG)
    pygame.draw.circle(image, (58, 70, 84), (390 * BIG, 130 * BIG), 46 * BIG)
    for _ in range(70):
        x, y = rng.randrange(width), rng.randrange(height // 2)
        pygame.draw.circle(image, (70, 84, 100), (x, y), rng.choice((2, 3, 4)))
    for row in range(260, 760, 22):
        for _ in range(46):
            t = row / 720
            color = (round(14 + 12 * t), round(34 + 30 * t) + rng.randrange(10), round(34 + 4 * t))
            blade(image, rng, rng.randrange(width), (row + rng.randrange(20)) * BIG, rng.randrange(18, 46) * BIG, color)
    return small(image).convert(24)


def mushroom() -> pygame.Surface:
    """Seta de 60×60 vista desde arriba, con lunares."""
    image = canvas(60, 60)
    center = (30 * BIG, 30 * BIG)
    for radius, color in ((28, (92, 24, 34)), (26, (196, 58, 58)), (20, (218, 82, 70)), (12, (234, 112, 88))):
        pygame.draw.circle(image, color, center, radius * BIG)
    pygame.draw.circle(image, (255, 238, 214), center, 6 * BIG)
    for i in range(6):
        angle = i * math.tau / 6 + 0.3
        spot = (center[0] + math.cos(angle) * 17 * BIG, center[1] + math.sin(angle) * 17 * BIG)
        pygame.draw.circle(image, (255, 238, 214), spot, (4 - i % 2) * BIG)
    return small(image)


def flower() -> pygame.Surface:
    """Flor abierta de 32×32."""
    image = canvas(32, 32)
    center = 16 * BIG
    for i in range(7):
        angle = i * math.tau / 7
        spot = (center + math.cos(angle) * 9 * BIG, center + math.sin(angle) * 9 * BIG)
        pygame.draw.circle(image, (150, 90, 200), spot, 6 * BIG)
        pygame.draw.circle(image, (206, 150, 240), spot, 4 * BIG)
    pygame.draw.circle(image, (255, 220, 110), (center, center), 6 * BIG)
    return small(image)


def bud() -> pygame.Surface:
    """Capullo cerrado de 32×32."""
    image = canvas(32, 32)
    center = 16 * BIG
    pygame.draw.circle(image, (34, 62, 44), (center, center), 13 * BIG)
    pygame.draw.circle(image, (62, 104, 66), (center, center), 11 * BIG)
    for i in range(3):
        angle = i * math.tau / 3 - math.pi / 2
        end = (center + math.cos(angle) * 9 * BIG, center + math.sin(angle) * 9 * BIG)
        pygame.draw.line(image, (120, 84, 150), (center, center), end, 4 * BIG)
    return small(image)


def leaf() -> pygame.Surface:
    """Hoja de 88×24 con el eje a 12 píxeles de la izquierda."""
    image = canvas(88, 24)
    top, bottom = [], []
    for i in range(41):
        t = i / 40
        half = 11 * math.sqrt(max(0.0, 1 - (1 - t / 0.14) ** 2)) if t < 0.14 else 11 - 6.5 * (t - 0.14) / 0.86
        if t > 0.93:
            half *= math.sqrt(max(0.0, 1 - ((t - 0.93) / 0.07) ** 2))
        top.append(((1 + t * 86) * BIG, (12 - half) * BIG))
        bottom.append(((1 + t * 86) * BIG, (12 + half) * BIG))
    pygame.draw.polygon(image, (126, 190, 74), top + bottom[::-1])
    pygame.draw.polygon(image, (52, 96, 44), top + bottom[::-1], 2 * BIG)
    pygame.draw.line(image, (214, 240, 140), (12 * BIG, 12 * BIG), (80 * BIG, 12 * BIG), BIG)
    for x in range(22, 76, 11):
        for side in (-1, 1):
            pygame.draw.line(image, (176, 222, 108), (x * BIG, 12 * BIG), ((x + 6) * BIG, (12 + side * 5) * BIG), BIG)
    pygame.draw.circle(image, (70, 52, 36), (12 * BIG, 12 * BIG), 4 * BIG)
    return small(image)


def firefly() -> pygame.Surface:
    """Luciérnaga de 26×26: cuerpo redondo que brilla y dos alas."""
    image = canvas(26, 26)
    center = 13 * BIG
    pygame.draw.circle(image, (110, 92, 30), (center, center), 11 * BIG)
    pygame.draw.circle(image, (246, 226, 92), (center, center), 10 * BIG)
    pygame.draw.circle(image, (255, 250, 190), (center, 15 * BIG), 6 * BIG)
    pygame.draw.circle(image, (74, 52, 36), (center, 6 * BIG), 4 * BIG)
    for x in (8, 18):
        pygame.draw.ellipse(image, (226, 240, 232), ((x - 3) * BIG, 8 * BIG, 6 * BIG, 10 * BIG))
    return small(image)


def halo(size: int, color: tuple[int, int, int]) -> pygame.Surface:
    """Luz redonda que se apaga hacia el borde, para sumarla con el modo "add"."""
    image = pygame.Surface((size, size))
    middle = (size - 1) / 2
    for y in range(size):
        for x in range(size):
            power = max(0.0, 1 - math.hypot(x - middle, y - middle) / middle) ** 2
            image.set_at((x, y), tuple(round(channel * power) for channel in color))
    return image


def light_fly() -> pygame.Surface:
    return halo(240, (150, 150, 60))


def light_mushroom() -> pygame.Surface:
    return halo(130, (150, 50, 40))


def light_flower() -> pygame.Surface:
    return halo(90, (130, 80, 160))


def main() -> None:
    for draw in (garden, mushroom, flower, bud, leaf, firefly, light_fly, light_mushroom, light_flower):
        destination = HERE / f"{draw.__name__}.png"
        pygame.image.save(draw(), str(destination))
        print(f"Escrito {destination}")


if __name__ == "__main__":
    main()
