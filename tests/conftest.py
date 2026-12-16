# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Configuración común de las pruebas.

Pygame se ejecuta sin pantalla real ni audio para poder verificar el motor en
integración continua. Las pruebas de ventana, entrada física y sonido siguen
siendo manuales.
"""

import importlib
import importlib.util
import os
import sys
from pathlib import Path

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


@pytest.fixture(autouse=True)
def save_folder(tmp_path, monkeypatch):
    """Lo que guarden los juegos (px.save) va a una carpeta temporal, nunca a la del usuario."""
    folder = tmp_path / "guardado"
    monkeypatch.setenv("PYPEX_SAVE_DIR", str(folder))
    return folder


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


DEFENSE = Path(__file__).resolve().parents[1] / "games" / "defense"


def defense(name):
    """Un módulo de Fortín (desde 0.5 son varios archivos que se importan entre sí).

    ``main`` se carga como ``fortin_main`` para no ocupar el nombre ``main``.
    """
    if str(DEFENSE) not in sys.path:
        sys.path.insert(0, str(DEFENSE))
    if name == "main":
        if "fortin_main" not in sys.modules:
            spec = importlib.util.spec_from_file_location("fortin_main", DEFENSE / "main.py")
            module = importlib.util.module_from_spec(spec)
            sys.modules["fortin_main"] = module
            spec.loader.exec_module(module)
        return sys.modules["fortin_main"]
    return importlib.import_module(name)
