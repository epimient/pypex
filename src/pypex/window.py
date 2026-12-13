# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""La ventana del juego (desde 0.6, D-050), como ``love.window``.

``px.run`` abre la ventana; este módulo la cambia mientras el juego está en
marcha::

    def keypressed(key):
        if key == "f11":
            px.window.set_fullscreen(not px.window.get_fullscreen())

En pantalla completa el juego conserva su resolución: se amplía al monitor
con franjas negras si la proporción no coincide, y el ratón sigue dando
coordenadas del juego.
"""

from __future__ import annotations

from . import graphics

__all__ = ["get_fullscreen", "get_title", "set_fullscreen", "set_size", "set_title"]

_media = None  # la ventana de px.run mientras el juego está en marcha


def _require(name: str):
    if _media is None:
        raise RuntimeError(
            f"px.window.{name} solo funciona con el juego en marcha: llámalo en load() o después."
        )
    return _media


def set_fullscreen(enabled: bool) -> None:
    """Pone o quita la pantalla completa (``love.window.setFullscreen``)."""
    media = _require("set_fullscreen")
    if not isinstance(enabled, bool):
        raise TypeError(f"set_fullscreen espera True o False, no {type(enabled).__name__}.")
    if enabled != media.fullscreen:
        graphics._replace_surface(media.set_fullscreen(enabled))


def get_fullscreen() -> bool:
    """``True`` si el juego está en pantalla completa."""
    return _require("get_fullscreen").fullscreen


def set_title(title: str) -> None:
    """Cambia el título de la ventana."""
    media = _require("set_title")
    if not isinstance(title, str) or not title:
        raise ValueError("El título debe ser texto no vacío.")
    media.set_title(title)


def get_title() -> str:
    """Título actual de la ventana."""
    return _require("get_title").title


def set_size(width: int, height: int) -> None:
    """Cambia la resolución del juego, como el tamaño que se pasó a ``px.run``.

    ``px.graphics.get_width()`` y ``get_height()`` devuelven el tamaño nuevo
    desde ese momento. En pantalla completa se sigue ampliando al monitor.
    """
    media = _require("set_size")
    for name, value in (("width", width), ("height", height)):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} debe ser un entero positivo; se recibió {value!r}.")
    graphics._replace_surface(media.set_size(width, height))


def _open(media) -> None:
    global _media
    _media = media


def _close() -> None:
    global _media
    _media = None
