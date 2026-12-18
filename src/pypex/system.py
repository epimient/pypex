# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Datos del sistema y abrir enlaces (desde 0.7, D-056).

::

    def keypressed(key):
        if key == "i":
            px.system.open_url("https://tu-usuario.itch.io/tu-juego")

    def draw():
        if px.system.get_os() == "windows":
            px.graphics.print("Alt+F4 para salir", 10, 10)
"""

from __future__ import annotations

import sys
import webbrowser
from urllib.parse import urlparse

__all__ = ["get_clipboard_text", "get_os", "open_url", "set_clipboard_text"]


def get_os() -> str:
    """``"linux"``, ``"windows"`` o ``"macos"``."""
    if sys.platform == "win32":
        return "windows"
    if sys.platform == "darwin":
        return "macos"
    return "linux"


def open_url(url: str) -> bool:
    """Abre una dirección ``http`` o ``https`` en el navegador; ``True`` si se pudo.

    Con ``pypex run --headless`` (pruebas y agentes) no abre nada y devuelve
    ``False``.
    """
    if not isinstance(url, str):
        raise TypeError(f"La dirección es texto, como \"https://itch.io\"; se recibió {url!r}.")
    parts = urlparse(url)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError(f"Solo se abren direcciones web completas (http:// o https://); se recibió {url!r}.")
    from . import core

    if core._options.fixed_step:
        return False
    return bool(webbrowser.open(url))


def _clipboard():
    import pygame

    if not pygame.display.get_init():
        raise RuntimeError("El portapapeles solo funciona con el juego en marcha (desde load()).")
    import pygame.scrap

    return pygame.scrap


def get_clipboard_text() -> str:
    """El texto copiado en el portapapeles del sistema; ``""`` si no hay (desde 0.10, D-070)."""
    return _clipboard().get_text() or ""


def set_clipboard_text(text: str) -> None:
    """Copia ``text`` al portapapeles del sistema, para pegarlo en otro programa (desde 0.10, D-070)."""
    if not isinstance(text, str):
        raise TypeError(f"set_clipboard_text espera texto, no {type(text).__name__}.")
    _clipboard().put_text(text)
