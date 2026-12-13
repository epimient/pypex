"""Genera las imágenes originales de Brinco con primitivas de Pygame.

Mosaicos (P02-03) y hojas de animación (P02-05): cada hoja tiene sus
fotogramas en fila, de izquierda a derecha. Desde la raíz del repositorio::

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


def stone():
    """Bloque de piedra gris con bisel; se usa para el carácter B."""
    image = tile()
    image.fill((70, 74, 86))
    pygame.draw.rect(image, (128, 134, 150), (2, 2, 28, 28), border_radius=3)
    pygame.draw.rect(image, (160, 166, 182), (2, 2, 28, 4), border_radius=2)
    for x, y, w in ((6, 10, 8), (17, 17, 9), (8, 23, 6)):
        pygame.draw.line(image, (95, 100, 115), (x, y), (x + w, y + 2), 2)
    return image


def spikes():
    image = tile()
    for i in range(4):
        x = i * 8
        pygame.draw.polygon(image, (200, 205, 215), [(x, 31), (x + 4, 20), (x + 8, 31)])
        pygame.draw.line(image, (240, 245, 255), (x + 4, 20), (x + 2, 27))
    return image


# --- Hojas de animación --------------------------------------------------------

SKIN, SHIRT, PANTS, SHOE, EYE = (235, 190, 150), (245, 160, 40), (40, 100, 70), (70, 45, 30), (20, 20, 30)
HAT, POMPOM = (40, 170, 165), (240, 240, 230)


def hero_frame(sheet, frame):
    """Personaje de 24×32 mirando a la derecha.

    0 quieto, 1-4 correr, 5 saltar/caer.
    """
    ox = frame * 24
    bob = 1 if frame in (2, 4) else 0  # al correr sube y baja un poco
    # Piernas: posición según el fotograma.
    legs = {0: (8, 14), 1: (5, 16), 2: (8, 13), 3: (11, 11), 4: (8, 13), 5: (5, 15)}[frame]
    for i, lx in enumerate(legs):
        lift = 3 if frame == 5 and i == 0 else 0
        pygame.draw.rect(sheet, PANTS, (ox + lx, 21 - bob - lift, 5, 8))
        pygame.draw.rect(sheet, SHOE, (ox + lx - (1 if i == 0 else 0), 28 - bob - lift, 6, 3))
    # Cuerpo, brazos, cabeza y gorra.
    pygame.draw.rect(sheet, SHIRT, (ox + 6, 12 - bob, 12, 10), border_radius=3)
    arm = {0: 0, 1: -3, 2: 0, 3: 3, 4: 0, 5: -6}[frame]
    pygame.draw.rect(sheet, SKIN, (ox + 16, 14 - bob + arm, 4, 6))
    pygame.draw.rect(sheet, SKIN, (ox + 4, 14 - bob - arm, 4, 6))
    pygame.draw.rect(sheet, SKIN, (ox + 6, 3 - bob, 12, 10), border_radius=4)
    # Gorro de lana redondeado con pompón, sin visera.
    pygame.draw.ellipse(sheet, HAT, (ox + 5, 0 - bob, 14, 9))
    pygame.draw.rect(sheet, HAT, (ox + 5, 4 - bob, 14, 3))
    pygame.draw.circle(sheet, POMPOM, (ox + 9, 1 - bob), 2)
    pygame.draw.rect(sheet, EYE, (ox + 14, 8 - bob, 2, 2))


def hero():
    sheet = pygame.Surface((24 * 6, 32), pygame.SRCALPHA)
    for frame in range(6):
        hero_frame(sheet, frame)
    return sheet


def enemy():
    """Escarabajo de 32×32 que camina hacia la derecha; 2 fotogramas."""
    sheet = pygame.Surface((64, 32), pygame.SRCALPHA)
    for frame in range(2):
        ox = frame * 32
        pygame.draw.ellipse(sheet, (110, 60, 150), (ox + 3, 10, 26, 18))
        pygame.draw.ellipse(sheet, (150, 95, 195), (ox + 7, 12, 14, 7))
        pygame.draw.line(sheet, (70, 35, 100), (ox + 16, 11), (ox + 16, 27), 2)
        pygame.draw.circle(sheet, (245, 245, 245), (ox + 25, 17), 4)
        pygame.draw.circle(sheet, (20, 20, 30), (ox + 26, 17), 2)
        for i, fx in enumerate((7, 15, 23)):
            step = 2 if (i + frame) % 2 else -2
            pygame.draw.line(sheet, (50, 30, 60), (ox + fx, 26), (ox + fx + step, 31), 3)
    return sheet


def coin():
    """Moneda de 16×16 que gira; 4 fotogramas de ancho decreciente."""
    sheet = pygame.Surface((64, 16), pygame.SRCALPHA)
    for frame, width in enumerate((14, 10, 4, 10)):
        ox = frame * 16
        rect = pygame.Rect(ox + (16 - width) // 2, 1, width, 14)
        pygame.draw.ellipse(sheet, (200, 140, 20), rect)
        pygame.draw.ellipse(sheet, (255, 215, 60), rect.inflate(-2, -2) if width > 4 else rect)
        if width > 4:
            pygame.draw.line(sheet, (255, 245, 170), (rect.centerx, 4), (rect.centerx, 11), 1)
    return sheet


def flag():
    """Meta de 32×64: banderín triangular en un poste de madera; 2 fotogramas."""
    sheet = pygame.Surface((64, 64), pygame.SRCALPHA)
    for frame in range(2):
        ox = frame * 32
        pygame.draw.rect(sheet, (130, 85, 45), (ox + 6, 6, 4, 58))
        pygame.draw.rect(sheet, (100, 65, 35), (ox + 3, 58, 10, 6))
        tip = 28 + (2 if frame else -1)
        wave = 2 if frame else -2
        pygame.draw.polygon(sheet, (230, 60, 140), [(ox + 10, 8), (ox + tip, 15 + wave), (ox + 10, 24)])
        pygame.draw.polygon(sheet, (250, 200, 225), [(ox + 12, 13), (ox + 17, 15 + wave // 2), (ox + 12, 18)])
    return sheet


if __name__ == "__main__":
    for name, make in (
        ("grass", grass), ("dirt", dirt), ("stone", stone), ("spikes", spikes),
        ("hero", hero), ("enemy", enemy), ("coin", coin), ("flag", flag),
    ):
        pygame.image.save(make(), str(HERE / f"{name}.png"))
    print("Imágenes generadas en", HERE)
