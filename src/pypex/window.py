# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""La ventana del juego (desde 0.6, D-050).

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

import pygame

from . import graphics

__all__ = ["get_desktop_size", "get_fullscreen", "get_title", "set_fullscreen", "set_icon", "set_size", "set_title"]

_media = None  # la ventana de px.run mientras el juego está en marcha


def _require(name: str):
    if _media is None:
        raise RuntimeError(
            f"px.window.{name} solo funciona con el juego en marcha: llámalo en load() o después."
        )
    return _media


def set_fullscreen(enabled: bool) -> None:
    """Pone o quita la pantalla completa."""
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


def set_icon(path) -> None:
    """Pone una imagen del juego como icono de la ventana y de la barra de tareas (desde 0.7).

    La ruta es relativa a la carpeta del juego, como en ``new_sprite``. Un
    PNG cuadrado de 32×32 o 64×64 píxeles se ve bien en todos los sistemas.
    """
    _require("set_icon")
    resolved = graphics._require_file("el icono", path)
    try:
        image = pygame.image.load(str(resolved))
    except pygame.error as error:
        raise ValueError(f"No se pudo leer el icono '{path}': {error}") from None
    pygame.display.set_icon(image)


def get_desktop_size() -> tuple[int, int]:
    """Ancho y alto en píxeles de la pantalla donde está la ventana (desde 0.7).

    Sirve para elegir un tamaño de ventana que quepa::

        width, height = px.window.get_desktop_size()
        px.window.set_size(width // 2, height // 2)
    """
    _require("get_desktop_size")
    sizes = pygame.display.get_desktop_sizes()
    # shortcut: con varios monitores da el primero; elegir monitor, cuando alguien lo pida.
    width, height = sizes[0] if sizes else pygame.display.get_surface().get_size()
    return int(width), int(height)


def _open(media) -> None:
    global _media
    _media = media


def _close() -> None:
    global _media
    _media = None
