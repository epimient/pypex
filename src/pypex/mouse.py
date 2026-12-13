# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Ratón al estilo de ``love.mouse``.

``px.mouse.get_position()`` dice dónde está el puntero, en píxeles de la
ventana, y ``px.mouse.is_down(1)`` si un botón está pulsado. Para reaccionar a
un clic, define en tu juego ``mousepressed(x, y, button)`` y
``mousereleased(x, y, button)``.

Los botones se numeran como en LÖVE: 1 izquierdo, 2 derecho, 3 central, y 4 y
5 los laterales si el ratón los tiene. La rueda no es un botón.
"""

from __future__ import annotations

import pygame

__all__ = ["get_position", "get_x", "get_y", "is_down"]

# Pygame numera 1 izquierdo, 2 central, 3 derecho, 4 y 5 la rueda y 6 y 7 los
# laterales; LÖVE (y PyPex) usan 1 izquierdo, 2 derecho, 3 central.
_FROM_PYGAME = {1: 1, 2: 3, 3: 2, 6: 4, 7: 5}
BUTTONS = (1, 2, 3, 4, 5)

_down: set[int] = set()
_position: tuple[int, int] = (0, 0)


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


def _handle(event: pygame.event.Event) -> list[tuple[str, tuple[int, int, int]]]:
    """Actualiza posición y botones con un evento y devuelve los avisos."""
    global _position
    if event.type == pygame.MOUSEMOTION:
        _position = tuple(event.pos)
        return []
    if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        _position = tuple(event.pos)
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
        # Como love.wheelmoved: y positivo hacia arriba, x hacia la derecha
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
    global _position
    _down.clear()
    _position = tuple(pygame.mouse.get_pos())


def _reset() -> None:
    global _position
    _down.clear()
    _position = (0, 0)
