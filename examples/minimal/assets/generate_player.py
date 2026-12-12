"""Genera el sprite del jugador usado por el ejemplo mínimo.

El PNG se versiona en el repositorio para que el ejemplo funcione sin pasos
extra. Ejecuta este script solo si necesitas regenerarlo::

    python examples/minimal/assets/generate_player.py
"""

from __future__ import annotations

from pathlib import Path

import pygame

HERE = Path(__file__).resolve().parent
OUTPUT = HERE / "player.png"


def build_player() -> pygame.Surface:
    """Nave de 32x32 con fondo transparente, dibujada solo con primitivas."""
    image = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.polygon(
        image,
        (60, 200, 255, 255),
        [(16, 2), (27, 25), (16, 20), (5, 25)],
    )
    pygame.draw.circle(image, (230, 250, 255, 255), (16, 13), 4)
    pygame.draw.rect(image, (255, 150, 60, 255), (10, 25, 4, 5))
    pygame.draw.rect(image, (255, 150, 60, 255), (18, 25, 4, 5))
    return image


def main() -> None:
    pygame.image.save(build_player(), str(OUTPUT))
    print(f"Escrito {OUTPUT}")


if __name__ == "__main__":
    main()
