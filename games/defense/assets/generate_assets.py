"""Genera las imágenes originales de Fortín con primitivas de Pygame.

Mosaicos y torres de 32×32; hojas de enemigos de 2 fotogramas de 24×24 en
fila; proyectiles. Todo mira a la derecha: el juego voltea con ``flip_x``.
Desde la raíz del repositorio::

    python games/defense/assets/generate_assets.py
"""

import math
from pathlib import Path

import pygame

HERE = Path(__file__).resolve().parent
SIZE = 32


def surface(width, height):
    return pygame.Surface((width, height), pygame.SRCALPHA)


# --- Mosaicos --------------------------------------------------------------------


def grass():
    image = surface(SIZE, SIZE)
    image.fill((86, 150, 72))
    for x, y in ((4, 5), (19, 3), (11, 14), (26, 12), (6, 24), (21, 25), (14, 29)):
        pygame.draw.line(image, (64, 122, 56), (x, y + 3), (x + 1, y), 1)
        pygame.draw.line(image, (64, 122, 56), (x + 2, y + 3), (x + 3, y + 1), 1)
    return image


def rock():
    image = grass()
    pygame.draw.polygon(image, (92, 88, 84), [(2, 28), (5, 8), (14, 2), (27, 5), (30, 20), (25, 30), (8, 31)])
    pygame.draw.polygon(image, (126, 121, 114), [(6, 22), (8, 9), (15, 5), (24, 8), (22, 17), (13, 20)])
    pygame.draw.line(image, (70, 66, 64), (15, 21), (24, 27), 2)
    return image


def water(frame):
    image = surface(SIZE, SIZE)
    image.fill((52, 104, 186))
    shift = 4 * frame
    for row, y in enumerate((6, 15, 24)):
        x0 = (row * 9 + shift) % SIZE
        for dx in range(0, 10):
            x = (x0 + dx) % SIZE
            pygame.draw.rect(image, (120, 170, 230), (x, y + round(math.sin(dx / 3)), 1, 2))
    return image


def exit_tile():
    """Cueva de la que salen los enemigos."""
    image = grass()
    pygame.draw.ellipse(image, (88, 70, 54), (1, 3, 30, 28))
    pygame.draw.ellipse(image, (26, 20, 18), (6, 10, 20, 20))
    return image


def castle():
    image = grass()
    stone, dark, roof = (196, 188, 168), (140, 132, 118), (178, 58, 64)
    pygame.draw.rect(image, stone, (5, 12, 22, 18))
    for x in (5, 12, 19):  # almenas
        pygame.draw.rect(image, stone, (x, 8, 5, 5))
    pygame.draw.rect(image, (70, 50, 40), (13, 20, 6, 10), border_top_left_radius=3, border_top_right_radius=3)
    pygame.draw.line(image, dark, (5, 18), (27, 18))
    pygame.draw.line(image, (90, 80, 70), (16, 1), (16, 9))
    pygame.draw.polygon(image, roof, [(17, 1), (25, 3), (17, 5)])  # banderín
    return image


# --- Torres --------------------------------------------------------------------


def base(image):
    pygame.draw.circle(image, (110, 92, 70), (16, 22), 11)
    pygame.draw.circle(image, (140, 118, 90), (16, 21), 9)


def ballesta():
    image = surface(SIZE, SIZE)
    base(image)
    wood, string = (150, 96, 46), (236, 226, 200)
    pygame.draw.rect(image, wood, (9, 16, 16, 4))           # cureña
    pygame.draw.arc(image, (110, 68, 34), (17, 6, 12, 24), -1.4, 1.4, 3)  # arco
    pygame.draw.line(image, string, (22, 7), (20, 18))
    pygame.draw.line(image, string, (22, 29), (20, 18))
    pygame.draw.line(image, (220, 220, 230), (12, 18), (29, 18), 1)       # virote
    return image


def bombarda():
    image = surface(SIZE, SIZE)
    base(image)
    pygame.draw.rect(image, (64, 66, 80), (8, 12, 20, 9), border_radius=3)  # cañón
    pygame.draw.rect(image, (40, 42, 52), (25, 11, 5, 11), border_radius=2)  # boca
    pygame.draw.circle(image, (150, 104, 50), (13, 23), 5)                  # rueda
    pygame.draw.circle(image, (96, 66, 34), (13, 23), 2)
    return image


# --- Enemigos (2 fotogramas de 24×24) -----------------------------------------------


def sheet(draw_frame):
    image = surface(48, 24)
    for frame in (0, 1):
        draw_frame(image, frame * 24, frame)
    return image


def snail(image, ox, frame):
    stretch = frame  # el cuerpo se estira al avanzar
    pygame.draw.rect(image, (214, 196, 140), (ox + 2, 15, 19 + stretch, 6), border_radius=3)
    pygame.draw.line(image, (214, 196, 140), (ox + 19 + stretch, 16), (ox + 21 + stretch, 10))
    pygame.draw.circle(image, (40, 30, 20), (ox + 21 + stretch, 10), 1)
    pygame.draw.circle(image, (232, 128, 40), (ox + 10, 11), 8)
    pygame.draw.circle(image, (180, 86, 24), (ox + 10, 11), 5, 2)
    pygame.draw.circle(image, (180, 86, 24), (ox + 10, 11), 2)


def hare(image, ox, frame):
    grey, light = (150, 150, 160), (196, 196, 206)
    pygame.draw.ellipse(image, grey, (ox + 3, 11, 15, 9))
    pygame.draw.circle(image, grey, (ox + 18, 11), 4)
    pygame.draw.ellipse(image, light, (ox + 16, 0, 3, 9))
    pygame.draw.ellipse(image, light, (ox + 19, 1, 3, 8))
    pygame.draw.circle(image, (20, 20, 30), (ox + 19, 10), 1)
    pygame.draw.circle(image, (236, 236, 240), (ox + 3, 13), 2)
    legs = ((5, 19), (14, 19)) if frame == 0 else ((2, 18), (17, 18))
    for x, y in legs:
        pygame.draw.rect(image, grey, (ox + x, y, 3, 4))


def boar(image, ox, frame):
    brown, dark = (96, 62, 40), (64, 40, 26)
    pygame.draw.ellipse(image, brown, (ox + 1, 6, 20, 14))
    pygame.draw.rect(image, dark, (ox + 4, 5, 12, 3))                      # crin
    pygame.draw.ellipse(image, brown, (ox + 15, 9, 9, 9))
    pygame.draw.rect(image, (200, 150, 130), (ox + 21, 12, 3, 4))          # hocico
    pygame.draw.line(image, (240, 236, 220), (ox + 21, 16), (ox + 23, 18))  # colmillo
    pygame.draw.circle(image, (20, 20, 20), (ox + 19, 11), 1)
    for x in ((3, 15) if frame == 0 else (5, 13)):
        pygame.draw.rect(image, dark, (ox + x, 18, 4, 5))


# --- Proyectiles -----------------------------------------------------------------


def bolt():
    image = surface(8, 8)
    pygame.draw.circle(image, (240, 236, 210), (4, 4), 3)
    pygame.draw.circle(image, (150, 96, 46), (4, 4), 1)
    return image


def ball():
    image = surface(10, 10)
    pygame.draw.circle(image, (40, 40, 48), (5, 5), 5)
    pygame.draw.circle(image, (110, 110, 124), (3, 3), 1)
    return image


if __name__ == "__main__":
    pygame.init()
    images = {
        "grass": grass(), "rock": rock(), "water1": water(0), "water2": water(1),
        "exit": exit_tile(), "castle": castle(),
        "ballesta": ballesta(), "bombarda": bombarda(),
        "caracol": sheet(snail), "liebre": sheet(hare), "jabali": sheet(boar),
        "bolt": bolt(), "ball": ball(),
    }
    for name, image in images.items():
        pygame.image.save(image, str(HERE / f"{name}.png"))
    print("Imágenes generadas en", HERE)
