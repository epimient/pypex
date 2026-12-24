# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Acciones: el juego pregunta por «saltar» y no por cada tecla (desde 0.13, D-079).

::

    def load():
        px.input.bind("saltar", "space", "up", "pad:a")
        px.input.bind("izquierda", "left", "a", "pad:leftx-", "pad:dpleft")
        px.input.bind("derecha", "right", "d", "pad:leftx+", "pad:dpright")

    def update(dt):
        x += px.input.get_axis("izquierda", "derecha") * 200 * dt

    def actionpressed(action):
        if action == "saltar":
            jump()

Un control es una tecla (``"space"``), un botón del ratón (``"mouse:1"``), un
botón de mando (``"pad:a"``, de cualquier mando, o ``"pad2:a"``, solo del
segundo) o un eje de mando: ``"pad:leftx+"`` es la palanca izquierda hacia la
derecha y ``"pad:triggerright"``, el gatillo derecho. Una palanca o un gatillo
cuentan como pulsados a partir de la mitad.
"""

from __future__ import annotations

import difflib
import re

from . import gamepad, keyboard, mouse

__all__ = ["bind", "clear", "get_axis", "get_bindings", "get_value", "is_down", "unbind"]

THRESHOLD = 0.5  # una palanca o un gatillo, a partir de aquí cuentan como pulsados
_STICKS = ("leftx", "lefty", "rightx", "righty")
_TRIGGERS = ("triggerleft", "triggerright")
_PAD = re.compile(r"pad(\d*):(\w+?)([+-]?)$")

_bindings: dict[str, list[tuple]] = {}  # acción -> controles, ya leídos
_texts: dict[str, list[str]] = {}  # acción -> controles, como los escribió el juego
_held: set[str] = set()  # acciones de las que ya se avisó con actionpressed


def _parse(control: object) -> tuple:
    """Un control escrito como texto -> tupla que se comprueba en cada consulta."""
    if not isinstance(control, str):
        raise TypeError(f"Un control se escribe como texto, como 'space', 'mouse:1' o 'pad:a'; "
                        f"se recibió {control!r}.")
    if control.startswith("mouse:"):
        number = control[6:]
        if not number.isdigit() or int(number) not in mouse.BUTTONS:
            raise ValueError(f"Botón de ratón desconocido: {control!r}. "
                             "Usa 'mouse:1' (izquierdo), 'mouse:2' (derecho) o 'mouse:3'.")
        return ("mouse", int(number))
    match = _PAD.match(control)
    if match:
        number, name, sign = match.groups()
        pad = int(number) if number else None
        if pad == 0:
            raise ValueError(f"Los mandos se numeran desde 1: {control!r}.")
        if name in _STICKS:
            if not sign:
                raise ValueError(f"Una palanca necesita sentido: {control!r} + o -, como 'pad:{name}+'.")
            return ("axis", name, 1 if sign == "+" else -1, pad)
        if sign:
            raise ValueError(f"Solo las palancas llevan + o -: {control!r}.")
        if name in _TRIGGERS:
            return ("axis", name, 1, pad)
        gamepad.is_down(name)  # ValueError con la lista de botones si no existe
        return ("button", name, pad)
    # El nombre que llega en keypressed: "enter" y "return" son la misma tecla.
    return ("key", keyboard.name(keyboard._code(control)))


def _pads(pad: int | None) -> range:
    return range(1, len(gamepad._slots) + 1) if pad is None else range(pad, pad + 1)


def _value(control: tuple) -> float:
    kind = control[0]
    if kind == "key":
        return 1.0 if keyboard.is_down(control[1]) else 0.0
    if kind == "mouse":
        return 1.0 if mouse.is_down(control[1]) else 0.0
    if kind == "button":
        return 1.0 if any(gamepad.is_down(control[1], pad) for pad in _pads(control[2])) else 0.0
    _, name, sign, pad = control
    return max([0.0] + [gamepad.get_axis(name, pad) * sign for pad in _pads(pad)])


def _known(action: object) -> list[tuple]:
    if not isinstance(action, str):
        raise TypeError(f"Una acción se nombra con texto, como 'saltar'; se recibió {action!r}.")
    controls = _bindings.get(action)
    if controls is None:
        close = difflib.get_close_matches(action, list(_bindings), n=1)
        hint = f" ¿Quisiste decir {close[0]!r}?" if close else f" Las que hay: {', '.join(_bindings) or 'ninguna'}."
        raise ValueError(f"Acción desconocida: {action!r}; créala antes con px.input.bind.{hint}")
    return controls


def bind(action: str, *controls: str) -> None:
    """Añade controles a una acción; la crea si no existía."""
    if not isinstance(action, str):
        raise TypeError(f"Una acción se nombra con texto, como 'saltar'; se recibió {action!r}.")
    if not action:
        raise ValueError("Una acción necesita un nombre.")
    if not controls:
        raise TypeError(f"bind necesita al menos un control: px.input.bind({action!r}, 'space').")
    parsed = [_parse(control) for control in controls]  # todos comprobados antes de cambiar nada
    for control, text in zip(parsed, controls):
        if control not in _bindings.setdefault(action, []):
            _bindings[action].append(control)
            _texts.setdefault(action, []).append(text)


def unbind(action: str, *controls: str) -> None:
    """Quita esos controles de la acción; sin controles, la acción entera."""
    _known(action)
    if not controls:
        del _bindings[action], _texts[action]
        _held.discard(action)
        return
    for control in [_parse(control) for control in controls]:
        if control in _bindings[action]:
            index = _bindings[action].index(control)
            del _bindings[action][index], _texts[action][index]


def get_bindings(action: str) -> list[str]:
    """Los controles de la acción, como se escribieron: para enseñarlos o cambiarlos."""
    _known(action)
    return list(_texts[action])


def clear() -> None:
    """Borra todas las acciones."""
    _bindings.clear()
    _texts.clear()
    _held.clear()


def get_value(action: str) -> float:
    """De 0 a 1: 1 con una tecla o un botón; con una palanca o un gatillo, lo que se empuje."""
    return max([0.0] + [_value(control) for control in _known(action)])


def is_down(action: str) -> bool:
    """``True`` si algún control de la acción está pulsado (una palanca, desde la mitad)."""
    return get_value(action) >= THRESHOLD


def get_axis(negative: str, positive: str) -> float:
    """De -1 a 1: ``positive`` menos ``negative``. Con palanca es gradual."""
    return get_value(positive) - get_value(negative)


# --- Enlace con el motor -----------------------------------------------------


def _changed(actions: list[str]) -> list[tuple[str, tuple[str]]]:
    """``actionreleased`` y después ``actionpressed`` de las acciones que cambiaron."""
    released, pressed = [], []
    for action in actions:
        down = is_down(action)
        if down and action not in _held:
            _held.add(action)
            pressed.append(("actionpressed", (action,)))
        elif not down and action in _held:
            _held.discard(action)
            released.append(("actionreleased", (action,)))
    return released + pressed  # primero lo que se suelta: una palanca que cruza de lado


def _react(name: str, args: tuple) -> list[tuple[str, tuple[str]]]:
    """Avisos de acción que produce un aviso de tecla, ratón o mando, en su orden."""
    if name in ("keypressed", "keyreleased"):
        wanted = [("key", args[0])]
    elif name in ("mousepressed", "mousereleased"):
        wanted = [("mouse", args[2])]
    elif name in ("gamepadpressed", "gamepadreleased"):
        wanted = [("button", args[1], None), ("button", args[1], args[0])]
    else:
        return []
    return _changed([action for action, controls in _bindings.items() if any(c in controls for c in wanted)])


def _poll() -> list[tuple[str, tuple[str]]]:
    """Una vez por fotograma: palancas, gatillos y mandos que se desconectan."""
    return _changed(list(_bindings))


def _open() -> None:
    clear()
