"""Configuración común de las pruebas.

Pygame se ejecuta sin pantalla real ni audio para poder verificar el motor en
integración continua. Las pruebas de ventana, entrada física y sonido siguen
siendo manuales.
"""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402
import pytest  # noqa: E402

from pypex import Game  # noqa: E402


@pytest.fixture(autouse=True)
def clean_pygame():
    """Garantiza que cada prueba empieza y termina con Pygame cerrado."""
    pygame.quit()
    yield
    pygame.quit()


@pytest.fixture
def game():
    return Game("prueba", 160, 120)
