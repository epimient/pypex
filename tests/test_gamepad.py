# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Mandos (``px.gamepad``), desde 0.7 (D-059), con eventos simulados.

Falta la prueba con un mando real: estas solo comprueban cómo PyPex traduce
los eventos de SDL.
"""

import pygame
import pytest

import pypex as px
from pypex import gamepad


@pytest.fixture
def fake_devices(monkeypatch):
    """Conectar el dispositivo ``n`` le da el instance_id ``100 + n``."""
    monkeypatch.setattr(gamepad, "_open_device", lambda index: 100 + index)


def added(index):
    return pygame.event.Event(pygame.CONTROLLERDEVICEADDED, device_index=index)


def removed(instance):
    return pygame.event.Event(pygame.CONTROLLERDEVICEREMOVED, instance_id=instance)


def button(instance, code, down=True):
    kind = pygame.CONTROLLERBUTTONDOWN if down else pygame.CONTROLLERBUTTONUP
    return pygame.event.Event(kind, instance_id=instance, button=code)


def axis(instance, code, value):
    return pygame.event.Event(pygame.CONTROLLERAXISMOTION, instance_id=instance, axis=code, value=value)


def test_buttons_axes_and_notices(frames, fake_devices):
    notices, seen = [], []

    def update(dt):
        seen.append((
            px.gamepad.get_count(),
            px.gamepad.is_down("a"),
            px.gamepad.is_down("a", 2),
            round(px.gamepad.get_axis("leftx"), 3),
            round(px.gamepad.get_axis("triggerright"), 3),
        ))

    frames([
        [added(0), button(100, pygame.CONTROLLER_BUTTON_A), axis(100, pygame.CONTROLLER_AXIS_LEFTX, -32768)],
        [axis(100, pygame.CONTROLLER_AXIS_LEFTX, 3000), axis(100, pygame.CONTROLLER_AXIS_TRIGGERRIGHT, 32767)],
        [button(100, pygame.CONTROLLER_BUTTON_A, down=False), added(1), button(101, pygame.CONTROLLER_BUTTON_A)],
        [removed(100)],
    ])
    px.run(game={
        "update": update,
        "gamepadadded": lambda n: notices.append(("added", n)),
        "gamepadremoved": lambda n: notices.append(("removed", n)),
        "gamepadpressed": lambda n, b: notices.append(("pressed", n, b)),
        "gamepadreleased": lambda n, b: notices.append(("released", n, b)),
    })
    assert seen[:4] == [
        (1, True, False, -1.0, 0.0),
        (1, True, False, 0.0, 1.0),  # 3000/32767 ≈ 0,09: dentro de la zona muerta
        (2, False, True, 0.0, 1.0),
        (1, False, True, 0.0, 0.0),  # el mando 1 se fue; el 2 conserva su número
    ]
    assert notices == [
        ("added", 1), ("pressed", 1, "a"),
        ("released", 1, "a"), ("added", 2), ("pressed", 2, "a"),
        ("removed", 1),
    ]


def test_a_new_gamepad_takes_the_free_number(frames, fake_devices):
    numbers = []
    frames([[added(0), added(1)], [removed(100)], [added(2)], [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a)]])
    px.run(game={"gamepadadded": numbers.append})
    assert numbers == [1, 2, 1]


def test_axis_outside_the_deadzone_starts_from_zero():
    gamepad._reset()
    gamepad._slots.append(7)
    gamepad._axes[7] = {"lefty": 0.15 + 0.85 / 2}
    assert gamepad.get_axis("lefty") == pytest.approx(0.5)
    gamepad._reset()


def test_bad_names_and_numbers():
    with pytest.raises(ValueError, match="Botón de mando desconocido.*dpup"):
        px.gamepad.is_down("cross")
    with pytest.raises(ValueError, match="Eje de mando desconocido"):
        px.gamepad.get_axis("left")
    with pytest.raises(ValueError, match="desde 1"):
        px.gamepad.is_down("a", 0)
    assert px.gamepad.is_down("a", 3) is False and px.gamepad.get_axis("leftx", 2) == 0.0


def test_callback_parameters_are_checked(frames):
    frames([])
    with pytest.raises(TypeError, match="gamepadpressed"):
        px.run(game={"gamepadpressed": lambda button: None})


def test_public_names():
    assert "gamepad" in px.__all__
    assert px.gamepad.__all__ == ["get_axis", "get_count", "is_down", "vibrate"]


class Motors:
    def __init__(self, works=True):
        self.works, self.calls = works, []

    def rumble(self, low, high, ms):
        self.calls.append((low, high, ms))
        return self.works

    def stop_rumble(self):
        self.calls.append("stop")


def test_vibrate_uses_both_motors_and_says_if_it_worked():
    gamepad._reset()
    motors, no_motors = Motors(), Motors(works=False)
    gamepad._slots.extend([7, 8])
    gamepad._devices.update({7: motors, 8: no_motors})
    assert px.gamepad.vibrate(0.5, 0.25) is True
    assert motors.calls == [(0.5, 0.5, 250)]
    assert px.gamepad.vibrate(0, 1) is True and motors.calls[-1] == "stop"
    assert px.gamepad.vibrate(1, 100) is True and motors.calls[-1] == (1, 1, 65535)  # tope de SDL
    assert px.gamepad.vibrate(1, 0.1, 2) is False  # mando sin motores
    assert px.gamepad.vibrate(1, 0.1, 3) is False  # no conectado
    gamepad._reset()


def test_vibrate_checks_its_arguments():
    with pytest.raises(ValueError, match="de 0 a 1"):
        px.gamepad.vibrate(1.5, 0.1)
    with pytest.raises(ValueError, match="negativa"):
        px.gamepad.vibrate(0.5, -1)
    for duration in (float("nan"), float("inf")):  # también sin mando conectado
        with pytest.raises(ValueError, match="infinita"):
            px.gamepad.vibrate(0.5, duration)
    with pytest.raises(TypeError, match="strength"):
        px.gamepad.vibrate("fuerte", 0.1)
    with pytest.raises(TypeError, match="duration"):
        px.gamepad.vibrate(0.5, None)
    with pytest.raises(ValueError, match="desde 1"):
        px.gamepad.vibrate(0.5, 0.1, 0)


def test_gamepad_tester_example_runs():
    """examples/mandos arranca y dibuja sin ningún mando conectado."""
    import subprocess
    import sys
    from pathlib import Path

    example = Path(__file__).resolve().parents[1] / "examples" / "mandos"
    result = subprocess.run(
        [sys.executable, "-m", "pypex", "run", "--headless", "--frames", "10", str(example)],
        capture_output=True, text=True, timeout=60,
        env={**__import__("os").environ, "SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"},
    )
    assert result.returncode == 0, result.stderr
