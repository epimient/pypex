# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Mandos de juego (desde 0.7, D-059).

::

    def update(dt):
        global x
        x += px.gamepad.get_axis("leftx") * 200 * dt
        if px.gamepad.is_down("dpright"):
            x += 200 * dt

    def gamepadpressed(gamepad, button):
        if button == "a":
            jump()

Los botones tienen los nombres estándar de SDL, iguales en un mando de Xbox,
de PlayStation o genérico: ``"a"`` es siempre el de abajo de los cuatro de la
derecha. Los mandos se numeran desde 1 en el orden en que se conectan; si uno
se desconecta, el siguiente que llegue ocupa su número.
"""

from __future__ import annotations

import pygame

__all__ = ["get_axis", "get_count", "is_down", "vibrate"]

_BUTTON_NAMES = {  # nombre de SDL -> nombre de PyPex
    "A": "a", "B": "b", "X": "x", "Y": "y", "BACK": "back", "START": "start", "LEFTSTICK": "leftstick",
    "RIGHTSTICK": "rightstick", "LEFTSHOULDER": "leftshoulder", "RIGHTSHOULDER": "rightshoulder",
    "DPAD_UP": "dpup", "DPAD_DOWN": "dpdown", "DPAD_LEFT": "dpleft", "DPAD_RIGHT": "dpright",
}
_AXIS_NAMES = {"LEFTX": "leftx", "LEFTY": "lefty", "RIGHTX": "rightx", "RIGHTY": "righty",
               "TRIGGERLEFT": "triggerleft", "TRIGGERRIGHT": "triggerright"}
# Algunos pygame-ce (el del navegador) no traen mandos: entonces no hay ninguno conectado.
_SUPPORTED = hasattr(pygame, "CONTROLLERDEVICEADDED")
BUTTONS = {getattr(pygame, f"CONTROLLER_BUTTON_{sdl}"): name
           for sdl, name in _BUTTON_NAMES.items() if hasattr(pygame, f"CONTROLLER_BUTTON_{sdl}")}
AXES = {getattr(pygame, f"CONTROLLER_AXIS_{sdl}"): name
        for sdl, name in _AXIS_NAMES.items() if hasattr(pygame, f"CONTROLLER_AXIS_{sdl}")}
_EVENT = {name: getattr(pygame, name, -1) for name in (
    "CONTROLLERDEVICEADDED", "CONTROLLERDEVICEREMOVED", "CONTROLLERBUTTONDOWN", "CONTROLLERBUTTONUP",
    "CONTROLLERAXISMOTION")}
# Las palancas nunca vuelven justo a 0: por debajo de esto cuentan como sueltas.
DEADZONE = 0.15

_slots: list[int | None] = []  # instance_id de SDL de cada mando; el índice + 1 es su número
_devices: dict[int, object] = {}  # mandos abiertos: SDL solo envía eventos de los abiertos
_down: dict[int, set[str]] = {}
_axes: dict[int, dict[str, float]] = {}


def _number(gamepad: object) -> int:
    if isinstance(gamepad, bool) or not isinstance(gamepad, int):
        raise TypeError(f"El número de mando debe ser un entero, no {type(gamepad).__name__}.")
    if gamepad < 1:
        raise ValueError(f"Los mandos se numeran desde 1; se recibió {gamepad!r}.")
    return gamepad


def _instance(gamepad: int) -> int | None:
    return _slots[gamepad - 1] if gamepad <= len(_slots) else None


def get_count() -> int:
    """Cuántos mandos hay conectados."""
    return sum(slot is not None for slot in _slots)


def is_down(button: str, gamepad: int = 1) -> bool:
    """``True`` si ``button`` está pulsado en el mando ``gamepad``; ``False`` si no está conectado.

    Botones: ``"a"``, ``"b"``, ``"x"``, ``"y"``, ``"start"``, ``"back"``,
    ``"leftshoulder"``, ``"rightshoulder"``, ``"leftstick"``, ``"rightstick"``,
    ``"dpup"``, ``"dpdown"``, ``"dpleft"`` y ``"dpright"``.
    """
    if not isinstance(button, str):
        raise TypeError(f"Un botón de mando se nombra con texto, como \"a\"; se recibió {button!r}.")
    if button not in _BUTTON_NAMES.values():
        raise ValueError(f"Botón de mando desconocido: {button!r}. Usa uno de: {', '.join(_BUTTON_NAMES.values())}.")
    instance = _instance(_number(gamepad))
    return instance is not None and button in _down.get(instance, ())


def get_axis(axis: str, gamepad: int = 1) -> float:
    """Posición de una palanca o un gatillo; 0 si el mando no está conectado.

    ``"leftx"``, ``"lefty"``, ``"rightx"`` y ``"righty"`` van de -1 a 1
    (izquierda y arriba son negativos); por debajo de 0,15 valen 0, para que el
    personaje no se mueva solo. ``"triggerleft"`` y ``"triggerright"`` van de 0
    a 1.
    """
    if not isinstance(axis, str):
        raise TypeError(f"Un eje de mando se nombra con texto, como \"leftx\"; se recibió {axis!r}.")
    if axis not in _AXIS_NAMES.values():
        raise ValueError(f"Eje de mando desconocido: {axis!r}. Usa uno de: {', '.join(_AXIS_NAMES.values())}.")
    instance = _instance(_number(gamepad))
    if instance is None:
        return 0.0
    value = _axes.get(instance, {}).get(axis, 0.0)
    if abs(value) < DEADZONE:
        return 0.0
    # Desde el borde de la zona muerta: así el movimiento empieza suave, sin salto.
    return (abs(value) - DEADZONE) / (1 - DEADZONE) * (1 if value > 0 else -1)


def vibrate(strength: float, duration: float, gamepad: int = 1) -> bool:
    """Hace vibrar el mando ``gamepad`` con ``strength`` (0 a 1) durante ``duration`` segundos (desde 0.10, D-064).

    Devuelve ``True`` si el mando vibra; ``False`` si no está conectado o no
    tiene motores. Una vibración nueva sustituye a la anterior y
    ``strength`` 0 la para.
    """
    for name, value in (("strength", strength), ("duration", duration)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} debe ser un número, no {type(value).__name__}.")
    if not 0 <= strength <= 1:
        raise ValueError(f"strength va de 0 a 1; se recibió {strength!r}.")
    if duration < 0:
        raise ValueError(f"duration no puede ser negativa; se recibió {duration!r}.")
    device = _devices.get(_instance(_number(gamepad)))
    if device is None:
        return False
    if strength == 0 or duration == 0:
        device.stop_rumble()
        return True
    # Los dos motores a la vez: el grave da el golpe y el agudo el zumbido.
    return bool(device.rumble(strength, strength, min(65535, round(duration * 1000))))


def _open_device(device_index: int) -> int | None:
    """Abre el mando ``device_index`` y devuelve su ``instance_id``; ``None`` si no se puede."""
    from pygame._sdl2 import controller  # experimental en pygame-ce: su uso queda aquí dentro

    try:
        device = controller.Controller(device_index)
        instance = device.as_joystick().get_instance_id()
    except (pygame.error, ValueError, IndexError):
        return None
    _devices[instance] = device
    return instance


def _handle(event: pygame.event.Event) -> list[tuple[str, tuple]]:
    """Avisos para el juego que produce un evento de Pygame."""
    if event.type == _EVENT["CONTROLLERDEVICEADDED"]:
        instance = _open_device(event.device_index)
        if instance is None or instance in _slots:
            return []
        if None in _slots:
            _slots[_slots.index(None)] = instance
        else:
            _slots.append(instance)
        _down[instance], _axes[instance] = set(), {}
        return [("gamepadadded", (_slots.index(instance) + 1,))]
    instance = getattr(event, "instance_id", None)
    if not isinstance(instance, int) or instance not in _slots:  # los huecos libres son None
        return []
    number = _slots.index(instance) + 1
    if event.type == _EVENT["CONTROLLERDEVICEREMOVED"]:
        _slots[number - 1] = None
        _down.pop(instance, None)
        _axes.pop(instance, None)
        _devices.pop(instance, None)
        return [("gamepadremoved", (number,))]
    if event.type in (_EVENT["CONTROLLERBUTTONDOWN"], _EVENT["CONTROLLERBUTTONUP"]) and event.button in BUTTONS:
        button = BUTTONS[event.button]
        if event.type == _EVENT["CONTROLLERBUTTONDOWN"]:
            _down[instance].add(button)
            return [("gamepadpressed", (number, button))]
        _down[instance].discard(button)
        return [("gamepadreleased", (number, button))]
    if event.type == _EVENT["CONTROLLERAXISMOTION"] and event.axis in AXES:
        _axes[instance][AXES[event.axis]] = max(-1.0, event.value / 32767)
    return []


def _open() -> None:
    _reset()
    if not _SUPPORTED:
        return
    try:
        from pygame._sdl2 import controller
    except ImportError:  # el pygame-ce del navegador tiene los eventos, pero no los mandos
        return
    controller.init()  # SDL avisa con CONTROLLERDEVICEADDED de cada mando, también de los ya conectados


def _reset() -> None:
    _slots.clear()
    _devices.clear()
    _down.clear()
    _axes.clear()
