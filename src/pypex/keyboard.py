# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Teclado.

``px.keyboard.is_down("left", "a")`` consulta teclas por nombre. Para
reaccionar a una pulsación concreta, define ``keypressed(key)`` en tu juego:
el motor la llama con el nombre de la tecla (``"space"``, ``"a"``, ``"f1"``).
"""

from __future__ import annotations

import pygame

__all__ = ["has_key_repeat", "is_down", "set_key_repeat"]

# Nombres de tecla. El primero de cada código es el que recibe keypressed().
_NAMED_KEYS: dict[str, int] = {
    "left": pygame.K_LEFT,
    "right": pygame.K_RIGHT,
    "up": pygame.K_UP,
    "down": pygame.K_DOWN,
    "space": pygame.K_SPACE,
    "escape": pygame.K_ESCAPE,
    "esc": pygame.K_ESCAPE,
    "return": pygame.K_RETURN,
    "enter": pygame.K_RETURN,
    "tab": pygame.K_TAB,
    "backspace": pygame.K_BACKSPACE,
    "delete": pygame.K_DELETE,
    "insert": pygame.K_INSERT,
    "home": pygame.K_HOME,
    "end": pygame.K_END,
    "pageup": pygame.K_PAGEUP,
    "pagedown": pygame.K_PAGEDOWN,
    "shift": pygame.K_LSHIFT,
    "lshift": pygame.K_LSHIFT,
    "rshift": pygame.K_RSHIFT,
    "ctrl": pygame.K_LCTRL,
    "lctrl": pygame.K_LCTRL,
    "rctrl": pygame.K_RCTRL,
    "alt": pygame.K_LALT,
    "lalt": pygame.K_LALT,
    "ralt": pygame.K_RALT,
    "minus": pygame.K_MINUS,
    "-": pygame.K_MINUS,
    "plus": pygame.K_PLUS,
    "equals": pygame.K_EQUALS,
    "=": pygame.K_EQUALS,
    "comma": pygame.K_COMMA,
    ",": pygame.K_COMMA,
    "period": pygame.K_PERIOD,
    ".": pygame.K_PERIOD,
    "slash": pygame.K_SLASH,
    "/": pygame.K_SLASH,
    "backslash": pygame.K_BACKSLASH,
    "\\": pygame.K_BACKSLASH,
    "semicolon": pygame.K_SEMICOLON,
    ";": pygame.K_SEMICOLON,
    "apostrophe": pygame.K_QUOTE,
    "'": pygame.K_QUOTE,
    "leftbracket": pygame.K_LEFTBRACKET,
    "[": pygame.K_LEFTBRACKET,
    "rightbracket": pygame.K_RIGHTBRACKET,
    "]": pygame.K_RIGHTBRACKET,
    "grave": pygame.K_BACKQUOTE,
    "`": pygame.K_BACKQUOTE,
}
for _letter in "abcdefghijklmnopqrstuvwxyz":
    _NAMED_KEYS[_letter] = getattr(pygame, f"K_{_letter}")
for _digit in "0123456789":
    _NAMED_KEYS[_digit] = getattr(pygame, f"K_{_digit}")
for _number in range(1, 13):
    _NAMED_KEYS[f"f{_number}"] = getattr(pygame, f"K_F{_number}")


_NAMES: dict[int, str] = {}
for _name, _code in _NAMED_KEYS.items():
    _NAMES.setdefault(_code, _name)

# Teclas sostenidas, actualizadas por el motor al inicio de cada fotograma.
_down: set[int] = set()
_repeat = False
REPEAT_DELAY, REPEAT_INTERVAL = 400, 40  # ms: espera antes de repetir y entre repeticiones


def _code(key: str) -> int:
    if not isinstance(key, str):
        raise TypeError(f"Una tecla se nombra con texto, no {type(key).__name__}.")
    code = _NAMED_KEYS.get(key.lower())
    if code is None:
        raise ValueError(
            f"Tecla desconocida: {key!r}. Usa nombres como 'left', 'a', 'space' o 'f1'."
        )
    return code


def name(code: int) -> str:
    """Nombre de PyPex para un código de tecla de Pygame."""
    return _NAMES.get(code) or pygame.key.name(code) or str(code)


def is_down(*keys: str) -> bool:
    """``True`` si alguna de las teclas indicadas está pulsada."""
    if not keys:
        raise TypeError("is_down necesita al menos una tecla, por ejemplo is_down('left').")
    return any(_code(key) in _down for key in keys)


def set_key_repeat(enabled: bool) -> None:
    """Con ``True``, una tecla mantenida repite ``keypressed`` (desde 0.15, D-084).

    Sirve para recorrer un menú o borrar texto sin soltar la tecla: la
    primera repetición llega a los 0,4 s y después unas 25 por segundo. Las
    acciones de ``px.input`` no se repiten. Cada partida empieza sin
    repetición, como en LÖVE.
    """
    global _repeat
    if not isinstance(enabled, bool):
        raise TypeError(f"set_key_repeat espera True o False, no {enabled!r}.")
    _repeat = enabled
    if pygame.display.get_init():
        pygame.key.set_repeat(*((REPEAT_DELAY, REPEAT_INTERVAL) if enabled else (0, 0)))


def has_key_repeat() -> bool:
    """``True`` si las teclas mantenidas repiten ``keypressed`` (desde 0.15)."""
    return _repeat


def _handle(event: pygame.event.Event) -> list[tuple[str, tuple[str]]]:
    """Actualiza las teclas sostenidas con un evento y devuelve los avisos."""
    if event.type == pygame.KEYDOWN:
        _down.add(event.key)
        return [("keypressed", (name(event.key),))]
    if event.type == pygame.KEYUP:
        _down.discard(event.key)
        return [("keyreleased", (name(event.key),))]
    if event.type == pygame.TEXTINPUT:
        # Texto ya compuesto por el sistema (acentos, ñ, mayúsculas): para
        # escribir nombres o mensajes (desde 0.6, D-053).
        return [("textinput", (event.text,))]
    if event.type == pygame.WINDOWFOCUSLOST:
        # Sin foco no llegan los KEYUP: se sueltan todas para que no se
        # queden pegadas (la nave seguiría moviéndose sola).
        notices = [("keyreleased", (name(code),)) for code in sorted(_down)]
        _down.clear()
        return notices
    return []


def _reset() -> None:
    _down.clear()
    if _repeat or pygame.display.get_init():
        set_key_repeat(False)
