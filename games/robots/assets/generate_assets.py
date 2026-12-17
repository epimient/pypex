"""Genera los PNG originales de Batalla de robots.

Cada robot es una tira de tres fotogramas de 32×32, mirando a la derecha:
quieto, golpe normal (brazo estirado) y golpe fuerte (pinza grande).
Desde la raíz del repositorio::

    python -m games.robots.assets.generate_assets
"""

from __future__ import annotations

from pathlib import Path

import pygame

HERE = Path(__file__).resolve().parent
# Color principal y sombra de cada robot (chatarra pintada).
PAINT = {
    "robot_orange.png": ((232, 128, 40), (150, 74, 24)),
    "robot_blue.png": ((60, 150, 230), (28, 80, 140)),
}
METAL, DARK, EYE = (150, 156, 168), (60, 62, 72), (255, 240, 120)


def robot(paint, shadow, frame: int) -> pygame.Surface:
    image = pygame.Surface((32, 32), pygame.SRCALPHA)
    # Orugas.
    pygame.draw.rect(image, DARK, (6, 26, 18, 6), border_radius=3)
    for x in (9, 15, 21):
        pygame.draw.circle(image, METAL, (x, 29), 2)
    # Cuerpo con remaches y una placa de otro tono.
    pygame.draw.rect(image, shadow, (7, 13, 16, 14), border_radius=2)
    pygame.draw.rect(image, paint, (8, 13, 14, 12), border_radius=2)
    pygame.draw.rect(image, METAL, (10, 17, 6, 5))
    for x, y in ((9, 14), (20, 14), (9, 23), (20, 23)):
        image.set_at((x, y), DARK)
    # Cabeza con visor y antena.
    pygame.draw.rect(image, shadow, (9, 4, 13, 10), border_radius=3)
    pygame.draw.rect(image, paint, (10, 4, 11, 8), border_radius=3)
    pygame.draw.rect(image, DARK, (14, 6, 7, 4))
    pygame.draw.rect(image, EYE, (17, 7, 3, 2))
    pygame.draw.line(image, METAL, (12, 4), (11, 0), 1)
    image.set_at((11, 0), EYE)
    # Brazo: recogido, estirado o con la pinza grande.
    if frame == 0:
        pygame.draw.rect(image, METAL, (20, 16, 5, 7))
        pygame.draw.rect(image, DARK, (21, 22, 4, 3))
    elif frame == 1:
        pygame.draw.rect(image, METAL, (20, 16, 9, 4))
        pygame.draw.rect(image, DARK, (28, 15, 4, 6))
    else:
        pygame.draw.rect(image, METAL, (20, 15, 6, 5))
        pygame.draw.rect(image, shadow, (25, 11, 7, 13), border_radius=2)
        pygame.draw.rect(image, DARK, (28, 14, 4, 2))
        pygame.draw.rect(image, DARK, (28, 20, 4, 2))
    return image


def strip(paint, shadow) -> pygame.Surface:
    image = pygame.Surface((96, 32), pygame.SRCALPHA)
    for frame in range(3):
        image.blit(robot(paint, shadow, frame), (32 * frame, 0))
    return image


def main() -> None:
    for name, (paint, shadow) in PAINT.items():
        destination = HERE / name
        pygame.image.save(strip(paint, shadow), str(destination))
        print(f"Escrito {destination}")


if __name__ == "__main__":
    main()
