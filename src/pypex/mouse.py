# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Ratón.

``px.mouse.get_position()`` dice dónde está el puntero, en píxeles de la
ventana, y ``px.mouse.is_down(1)`` si un botón está pulsado. Para reaccionar a
un clic, define en tu juego ``mousepressed(x, y, button)`` y
``mousereleased(x, y, button)``.

Los botones se numeran así: 1 izquierdo, 2 derecho, 3 central, y 4 y
5 los laterales si el ratón los tiene. La rueda no es un botón.
"""

from __future__ import annotations

import math

import pygame

from . import graphics

__all__ = ["get_position", "get_relative_mode", "get_x", "get_y", "is_down", "is_grabbed", "is_visible",
           "set_cursor", "set_grabbed", "set_position", "set_relative_mode", "set_visible"]

_CURSORS = {"arrow": pygame.SYSTEM_CURSOR_ARROW, "hand": pygame.SYSTEM_CURSOR_HAND,
            "crosshair": pygame.SYSTEM_CURSOR_CROSSHAIR, "ibeam": pygame.SYSTEM_CURSOR_IBEAM,
            "wait": pygame.SYSTEM_CURSOR_WAIT}

# Pygame numera 1 izquierdo, 2 central, 3 derecho, 4 y 5 la rueda y 6 y 7 los
# laterales; PyPex usa 1 izquierdo, 2 derecho, 3 central.
_FROM_PYGAME = {1: 1, 2: 3, 3: 2, 6: 4, 7: 5}
BUTTONS = (1, 2, 3, 4, 5)

_down: set[int] = set()
_position: tuple[int, int] = (0, 0)
_visible = True
_grabbed = False
_relative = False
_image: tuple | None = None  # (sprite, x, y) del cursor con imagen, para rehacerlo al cambiar la escala


def get_position() -> tuple[int, int]:
    """Posición ``(x, y)`` del puntero dentro de la ventana."""
    return _position


def get_x() -> int:
    return _position[0]


def get_y() -> int:
    return _position[1]


def is_down(*buttons: int) -> bool:
    """``True`` si alguno de los botones indicados está pulsado."""
    if not buttons:
        raise TypeError("is_down necesita al menos un botón, por ejemplo is_down(1).")
    for button in buttons:
        if isinstance(button, bool) or not isinstance(button, int):
            raise TypeError(f"Los botones son números (1 izquierdo, 2 derecho, 3 central), no {button!r}.")
        if button not in BUTTONS:
            raise ValueError(f"Botón desconocido: {button}. Usa 1 (izquierdo), 2 (derecho), 3 (central), 4 o 5.")
    return any(button in _down for button in buttons)


def set_visible(visible: bool) -> None:
    """Muestra u oculta el puntero del sistema sobre la ventana (desde 0.8).

    Sirve para dibujar un cursor propio, o mientras se juega con mando. Al
    empezar cada partida vuelve a verse.
    """
    global _visible
    if not isinstance(visible, bool):
        raise TypeError(f"set_visible espera True o False, no {visible!r}.")
    _visible = visible
    if pygame.display.get_init():
        pygame.mouse.set_visible(visible)


def is_visible() -> bool:
    """``True`` si el puntero del sistema se ve (desde 0.8)."""
    return _visible


def set_cursor(cursor: str | graphics.Sprite, x: int = 0, y: int = 0) -> None:
    """Cambia el cursor; cada partida vuelve a ``arrow`` (desde 0.13).

    ``cursor`` es el nombre de uno del sistema o, desde 0.15 (D-085), una
    imagen de ``new_sprite``: ``(x, y)`` es su punta, en píxeles de la imagen.
    La imagen se amplía con ``px.window.set_scale``, como el resto del juego.
    """
    global _image
    if isinstance(cursor, graphics.Sprite):
        for name, value in (("x", x), ("y", y)):
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} es la punta del cursor en píxeles enteros, no {value!r}.")
        if not (0 <= x < cursor.width and 0 <= y < cursor.height):
            raise ValueError(f"La punta ({x}, {y}) cae fuera de la imagen de {cursor.width}x{cursor.height}.")
    elif not isinstance(cursor, str):
        raise TypeError(f"El cursor es un nombre en texto o una imagen de new_sprite, no {cursor!r}.")
    elif cursor not in _CURSORS:
        raise ValueError(f"Cursor desconocido: {cursor!r}. Usa {', '.join(_CURSORS)} o una imagen de new_sprite.")
    elif (x, y) != (0, 0):
        raise TypeError("x e y solo sirven con un cursor de imagen; los del sistema ya tienen su punta.")
    if not pygame.display.get_init():
        raise RuntimeError("px.mouse.set_cursor solo funciona con el juego en marcha: llámalo en load() o después.")
    if isinstance(cursor, str):
        _image = None
        pygame.mouse.set_cursor(pygame.cursors.Cursor(_CURSORS[cursor]))
        return
    _image = (cursor, x, y)
    _apply_image()


def _apply_image() -> None:
    """Pone el cursor de imagen a la escala actual de la ventana."""
    sprite, x, y = _image
    k = graphics._window_scale
    image = pygame.transform.scale(sprite._surface, (sprite.width * k, sprite.height * k))
    pygame.mouse.set_cursor(pygame.cursors.Cursor((x * k, y * k), image))


def _rescale() -> None:
    """Tras ``px.window.set_scale``: el cursor de imagen, al nuevo tamaño."""
    if _image is not None:
        _apply_image()


def set_position(x: float, y: float) -> None:
    """Lleva el puntero a ``(x, y)``, en píxeles del juego (desde 0.15, D-085).

    No mueve nada con el modo relativo. Algunos sistemas (Wayland, por
    ejemplo) no dejan mover el puntero a un programa; entonces no pasa nada.
    """
    global _position
    for name, value in (("x", x), ("y", y)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} debe ser un número, no {type(value).__name__}.")
        if not math.isfinite(value):
            raise ValueError(f"{name} debe ser un número finito; se recibió {value}.")
    if not pygame.display.get_init():
        raise RuntimeError("px.mouse.set_position solo funciona con el juego en marcha: llámalo en load() o después.")
    k = graphics._window_scale
    pygame.mouse.set_pos(round(x * k), round(y * k))
    _position = (int(x), int(y))


def set_grabbed(grabbed: bool) -> None:
    """Con ``True``, el puntero no puede salir de la ventana (desde 0.10, D-070).

    Útil en pantalla completa con varios monitores, o para apuntar sin que el
    ratón se escape. Cada partida empieza sin atrapar.
    """
    global _grabbed
    if not isinstance(grabbed, bool):
        raise TypeError(f"set_grabbed espera True o False, no {grabbed!r}.")
    _grabbed = grabbed
    if pygame.display.get_init():
        pygame.event.set_grab(grabbed)


def is_grabbed() -> bool:
    """``True`` si el puntero está atrapado en la ventana (desde 0.10)."""
    return _grabbed


def set_relative_mode(enabled: bool) -> bool:
    """Con ``True``, el puntero se oculta y no tiene límites: solo cuenta cuánto se mueve (desde 0.10, D-070).

    El movimiento llega a ``mousemoved(x, y, dx, dy)`` en ``dx`` y ``dy``:
    sirve para girar una cámara o apuntar. Cada partida empieza sin él.
    Devuelve ``False`` si el sistema no tiene modo relativo; el ratón sigue
    entonces como siempre.
    """
    global _relative
    if not isinstance(enabled, bool):
        raise TypeError(f"set_relative_mode espera True o False, no {enabled!r}.")
    if pygame.display.get_init():
        try:
            pygame.mouse.set_relative_mode(enabled)
        except pygame.error:
            _relative = False
            return not enabled  # sin modo relativo, apagarlo siempre funciona
    _relative = enabled
    return True


def get_relative_mode() -> bool:
    """``True`` si el ratón está en modo relativo (desde 0.10)."""
    return _relative


def _game(position) -> tuple[int, int]:
    """Del píxel de la ventana al del juego (con ``px.window.set_scale``, D-062)."""
    return position[0] // graphics._window_scale, position[1] // graphics._window_scale


def _handle(event: pygame.event.Event) -> list[tuple[str, tuple[int, int, int]]]:
    """Actualiza posición y botones con un evento y devuelve los avisos."""
    global _position
    if event.type == pygame.MOUSEMOTION:
        _position = _game(event.pos)
        scale = graphics._window_scale
        # Desde 0.10 (D-070), como love.mousemoved; dx y dy en píxeles del juego.
        return [("mousemoved", (*_position, event.rel[0] / scale, event.rel[1] / scale))]
    if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        _position = _game(event.pos)
        button = _FROM_PYGAME.get(event.button)
        if button is None:
            return []  # la rueda llega también como botones 4 y 5 de Pygame
        if event.type == pygame.MOUSEBUTTONDOWN:
            _down.add(button)
            return [("mousepressed", (*_position, button))]
        if button not in _down:
            return []  # se pulsó fuera de la ventana
        _down.discard(button)
        return [("mousereleased", (*_position, button))]
    if event.type == pygame.MOUSEWHEEL:
        # y positivo hacia arriba, x hacia la derecha
        # (desde 0.6, D-053).
        return [("wheelmoved", (event.x, event.y))]
    if event.type == pygame.WINDOWFOCUSLOST:
        # Igual que con el teclado: sin foco no llega la suelta del botón.
        notices = [("mousereleased", (*_position, button)) for button in sorted(_down)]
        _down.clear()
        return notices
    return []


def _open() -> None:
    """Posición inicial: donde esté el puntero al abrir la ventana."""
    global _position, _visible, _grabbed, _relative, _image
    _down.clear()
    _image = None
    _position = tuple(pygame.mouse.get_pos())
    _visible, _grabbed, _relative = True, False, False
    pygame.mouse.set_visible(True)
    try:
        set_cursor("arrow")
    except pygame.error:
        pass  # el controlador de vídeo ficticio de las pruebas no crea cursores del sistema
    pygame.event.set_grab(False)
    set_relative_mode(False)


def _reset() -> None:
    global _position, _visible, _grabbed, _relative, _image
    _down.clear()
    _image = None
    _position = (0, 0)
    _visible, _grabbed, _relative = True, False, False
