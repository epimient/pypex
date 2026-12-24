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

Desde 0.8 (D-062), ``set_scale(2)`` abre la ventana al doble sin cambiar las
coordenadas del juego: el texto y las formas se dibujan a la resolución de la
ventana, nítidos, y las imágenes se amplían sin suavizar.
"""

from __future__ import annotations

import pygame

from . import graphics, mouse

__all__ = ["get_desktop_size", "get_fullscreen", "get_scale", "get_title", "set_fullscreen", "set_icon",
           "set_scale", "set_size", "set_title"]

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
    if not isinstance(title, str):
        raise TypeError(f"El título debe ser texto, no {type(title).__name__}.")
    if not title:
        raise ValueError("El título debe ser texto no vacío.")
    media.set_title(title)


def get_title() -> str:
    """Título actual de la ventana."""
    return _require("get_title").title


def set_size(width: int, height: int) -> None:
    """Cambia la resolución del juego, como el tamaño que se pasó a ``px.run``.

    ``px.graphics.get_width()`` y ``get_height()`` devuelven el tamaño nuevo
    desde ese momento. En pantalla completa se sigue ampliando al monitor.
    Conserva la escala de ``set_scale`` si la ventana nueva cabe; si no, la
    baja hasta la mayor que quepa.
    """
    media = _require("set_size")
    for name, value in (("width", width), ("height", height)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} debe ser un entero, no {type(value).__name__}.")
        if value <= 0:
            raise ValueError(f"{name} debe ser un entero positivo; se recibió {value!r}.")
    surface = media.set_size(width, height)
    scale = _fitting(media.scale, width, height)
    if scale != media.scale:
        graphics._set_scale(scale, media.set_scale(scale))
        mouse._rescale()
    else:
        graphics._replace_surface(surface)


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


def set_scale(scale: int) -> None:
    """Amplía la ventana ``scale`` veces sin cambiar las coordenadas del juego (desde 0.8).

    Un juego de 640×480 con ``set_scale(2)`` se ve en una ventana de
    1280×960, pero sigue dibujando, moviendo y recibiendo el ratón en
    640×480. El texto y las formas se dibujan a la resolución de la ventana,
    nítidos; las imágenes se amplían sin suavizar, con el píxel limpio. Si la
    ventana no cabe en la pantalla, se usa la mayor escala que quepa (como
    mínimo 1): ``get_scale()`` dice cuál.
    """
    media = _require("set_scale")
    if isinstance(scale, bool) or not isinstance(scale, int):
        raise TypeError(f"set_scale espera un entero (1, 2, 3…), no {type(scale).__name__}.")
    if scale < 1:
        raise ValueError(f"La escala es de al menos 1; se recibió {scale}.")
    scale = _fitting(scale, graphics.get_width(), graphics.get_height())
    if scale != media.scale:
        graphics._set_scale(scale, media.set_scale(scale))
        mouse._rescale()


def get_scale() -> int:
    """Cuántas veces se amplía la ventana; 1 si no se llamó a ``set_scale`` (desde 0.8)."""
    return _require("get_scale").scale


def _fitting(scale: int, width: int, height: int) -> int:
    """La mayor escala, hasta ``scale``, con la que la ventana cabe en la pantalla."""
    desktop_width, desktop_height = get_desktop_size()
    # shortcut: deja un 10 % del alto para la barra de título y la de tareas; un
    # monitor con otra disposición podría admitir un poco más.
    while scale > 1 and (width * scale > desktop_width or height * scale > desktop_height * 0.9):
        scale -= 1
    return scale


def _open(media) -> None:
    global _media
    _media = media


def _close() -> None:
    global _media
    _media = None
