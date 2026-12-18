# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Desde 0.10 (D-070): px.math.noise, ratón atrapado y relativo, mousemoved y portapapeles."""

import random

import pygame
import pytest

import pypex as px


# --- Ruido ------------------------------------------------------------------------


def test_noise_is_between_0_and_1_and_always_the_same():
    rng = random.Random(4)
    points = [(rng.uniform(-500, 500), rng.uniform(-500, 500), rng.uniform(-500, 500)) for _ in range(3000)]
    for x, y, z in points:
        for value in (px.math.noise(x), px.math.noise(x, y), px.math.noise(x, y, z)):
            assert 0.0 <= value <= 1.0
    assert px.math.noise(1.3, 2.7) == px.math.noise(1.3, 2.7)
    assert px.math.noise(1.3, 2.7, 0.4) == px.math.noise(1.3, 2.7, 0.4)


def test_noise_is_smooth_but_varied():
    values = [px.math.noise(x * 0.01, 3.3) for x in range(2000)]
    assert max(abs(a - b) for a, b in zip(values, values[1:])) < 0.05  # cerca, parecido
    assert max(values) - min(values) > 0.5  # lejos, distinto
    spread = [px.math.noise(x * 0.37, y * 0.37) for x in range(60) for y in range(60)]
    assert min(spread) < 0.2 and max(spread) > 0.8  # usa casi todo el rango


def test_noise_checks_its_arguments():
    with pytest.raises(TypeError, match="x debe ser un número"):
        px.math.noise("1")
    with pytest.raises(ValueError, match="finito"):
        px.math.noise(1.0, float("nan"))
    with pytest.raises(TypeError, match="necesita también y"):
        px.math.noise(1.0, None, 2.0)
    assert px.math.__all__ == ["noise"] and "math" in px.__all__


# --- Ratón ---------------------------------------------------------------------------


def motion(x, y, dx, dy):
    return pygame.event.Event(pygame.MOUSEMOTION, pos=(x, y), rel=(dx, dy), buttons=(0, 0, 0))


def test_mousemoved_gets_position_and_movement(frames):
    seen = []
    frames([[motion(30, 40, 5, -2)], [motion(31, 40, 1, 0)]])
    px.run(game={"mousemoved": lambda x, y, dx, dy: seen.append((x, y, dx, dy))})
    assert seen == [(30, 40, 5, -2), (31, 40, 1, 0)]


def test_relative_mode_that_the_system_lacks_returns_false(frames, monkeypatch):
    def missing(enabled):
        raise pygame.error("No relative mode implementation available")

    seen = []
    frames([])
    px.run(game={"load": lambda: seen.append(px.mouse.set_relative_mode(True))})
    monkeypatch.setattr(pygame.mouse, "set_relative_mode", missing)
    frames([])
    px.run(game={"load": lambda: seen.extend([px.mouse.set_relative_mode(True), px.mouse.get_relative_mode(),
                                              px.mouse.set_relative_mode(False)])})
    assert seen[1:] == [False, False, True]


def test_mousemoved_is_in_game_pixels_with_a_bigger_window(frames):
    seen = []
    frames([[motion(60, 80, 10, -4)]])
    px.run("ratón", 160, 120, game={"load": lambda: px.window.set_scale(2),
                                     "mousemoved": lambda x, y, dx, dy: seen.append((x, y, dx, dy))})
    assert seen == [(30, 40, 5.0, -2.0)]


def test_mousemoved_parameters_are_checked(frames):
    frames([])
    with pytest.raises(TypeError, match="mousemoved"):
        px.run(game={"mousemoved": lambda x, y: None})


def test_grab_and_relative_mode_and_each_run_starts_without_them(frames):
    seen = {}

    def load():
        px.mouse.set_grabbed(True)
        works = px.mouse.set_relative_mode(True)  # False donde SDL no lo tiene (el ficticio de Windows)
        seen["on"] = (px.mouse.is_grabbed(), px.mouse.get_relative_mode() == works)

    frames([])
    px.run(game={"load": load})
    frames([])
    px.run(game={"load": lambda: seen.update(next=(px.mouse.is_grabbed(), px.mouse.get_relative_mode()))})
    assert seen == {"on": (True, True), "next": (False, False)}
    with pytest.raises(TypeError, match="True o False"):
        px.mouse.set_grabbed(1)
    with pytest.raises(TypeError, match="True o False"):
        px.mouse.set_relative_mode("sí")


# --- Portapapeles ---------------------------------------------------------------------


def test_clipboard_copies_and_pastes_text(frames):
    seen = {}

    def load():
        px.system.set_clipboard_text("mapa-1234")
        seen["text"] = px.system.get_clipboard_text()

    frames([])
    px.run(game={"load": load})
    assert seen["text"] == "mapa-1234"
    with pytest.raises(RuntimeError, match="juego en marcha"):
        px.system.get_clipboard_text()


def test_clipboard_only_takes_text(frames):
    errors = []

    def load():
        with pytest.raises(TypeError, match="espera texto"):
            px.system.set_clipboard_text(1234)
        errors.append("ok")

    frames([])
    px.run(game={"load": load})
    assert errors == ["ok"]
