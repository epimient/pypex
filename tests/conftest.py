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

import pypex as px  # noqa: E402
from pypex import audio, graphics  # noqa: E402
from pypex._pygame import Media  # noqa: E402


@pytest.fixture(autouse=True)
def clean_pygame():
    """Garantiza que cada prueba empieza y termina con Pygame cerrado."""
    pygame.quit()
    yield
    audio._close()
    graphics._close()
    pygame.quit()


@pytest.fixture
def canvas(tmp_path):
    """Lienzo de 120×80 con ``px.graphics`` abierto y raíz en ``tmp_path``."""
    pygame.init()
    surface = pygame.Surface((120, 80))
    graphics._open(surface, tmp_path)
    return surface


def key(name, down=True):
    """Evento de teclado de Pygame para una tecla por nombre."""
    code = getattr(pygame, f"K_{name.upper()}" if len(name) > 1 else f"K_{name}")
    return pygame.event.Event(pygame.KEYDOWN if down else pygame.KEYUP, key=code)


@pytest.fixture
def frames(monkeypatch):
    """Simula fotogramas: recibe una lista de listas de eventos.

    Al agotarse, pide ``px.quit()`` y el motor termina ese último fotograma.
    """

    def script(per_frame, dt=0.016):
        events = iter(per_frame)

        def poll(self):
            batch = next(events, None)
            if batch is None:
                px.quit()
                return []
            return list(batch)

        monkeypatch.setattr(Media, "poll_events", poll)
        monkeypatch.setattr(Media, "tick", lambda self: dt)

    return script


def playing(brinco, **overrides):
    """Brinco listo para jugar, saltándose la pantalla de inicio."""

    def load():
        brinco.load()
        brinco.new_game()

    return {**vars(brinco), "load": load, **overrides}
