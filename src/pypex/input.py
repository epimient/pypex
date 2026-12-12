"""Entrada por acciones configurables.

El juego declara acciones con nombres propios (``"left"``, ``"shoot"``) y las
asocia a teclas. La lógica nunca depende de constantes de Pygame.
"""

from __future__ import annotations

from collections.abc import Sequence

import pygame

__all__ = ["Input"]

Key = str | int

# Nombres de tecla sin depender de pygame.init(). Se amplía cuando un juego
# necesite más teclas, no por anticipado.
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


def _key_code(key: Key) -> int:
    if isinstance(key, bool):
        raise TypeError("Una tecla no puede ser un booleano.")
    if isinstance(key, int):
        return key
    if isinstance(key, str):
        code = _NAMED_KEYS.get(key.lower())
        if code is None:
            raise ValueError(
                f"Tecla desconocida: {key!r}. Usa nombres como 'left', 'a' o "
                "'space', o una constante de tecla entera."
            )
        return code
    raise TypeError(
        f"Una tecla debe ser un nombre de texto o un código entero, no "
        f"{type(key).__name__}."
    )


class Input:
    """Estado de las acciones de entrada, actualizado una vez por frame."""

    def __init__(self) -> None:
        self._bindings: dict[str, set[int]] = {}
        self._down: set[int] = set()
        self._active: set[str] = set()
        self._previous: set[str] = set()

    def bind(self, action: str, key: Key) -> None:
        """Asocia una tecla a una acción; varias teclas pueden compartir acción."""
        if not isinstance(action, str) or not action:
            raise ValueError("El nombre de una acción debe ser texto no vacío.")
        self._bindings.setdefault(action, set()).add(_key_code(key))

    def is_pressed(self, action: str) -> bool:
        """``True`` mientras alguna tecla asociada está sostenida."""
        self._require(action)
        return action in self._active

    def just_pressed(self, action: str) -> bool:
        """``True`` solo en el frame en que la acción pasa a activa."""
        self._require(action)
        return action in self._active and action not in self._previous

    def just_released(self, action: str) -> bool:
        """``True`` solo en el frame en que la acción deja de estar activa."""
        self._require(action)
        return action in self._previous and action not in self._active

    def _require(self, action: str) -> None:
        if action not in self._bindings:
            registered = ", ".join(sorted(self._bindings)) or "ninguna"
            raise KeyError(
                f"Acción de entrada desconocida: {action!r}. "
                f"Acciones registradas: {registered}."
            )

    def _begin_frame(self, events: Sequence[pygame.event.Event]) -> None:
        """Actualiza teclas sostenidas y estados de acción al inicio del frame."""
        self._previous = self._active
        for event in events:
            if event.type == pygame.KEYDOWN:
                self._down.add(event.key)
            elif event.type == pygame.KEYUP:
                self._down.discard(event.key)
        self._active = {
            action
            for action, keys in self._bindings.items()
            if keys & self._down
        }
