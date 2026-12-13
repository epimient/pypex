# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Teclado: is_down y nombres de tecla."""

import pytest

import pypex as px
from pypex import keyboard

from .conftest import key


def test_is_down_follows_held_keys(frames):
    states = []
    frames([[key("left")], [], [key("left", down=False)]])
    px.run(game={"update": lambda dt: states.append(keyboard.is_down("left"))})
    assert states == [True, True, False, False]


def test_is_down_accepts_several_keys(frames):
    states = []
    frames([[key("d")], [key("d", down=False)]])
    px.run(game={"update": lambda dt: states.append(keyboard.is_down("right", "d"))})
    assert states == [True, False, False]


def test_keys_are_released_after_run(frames):
    frames([[key("space")]])
    px.run(game={})
    assert keyboard.is_down("space") is False


def test_keypressed_receives_friendly_names(frames):
    names = []
    frames([[key("return"), key("escape"), key("f1"), key("space"), key("7")]])
    px.run(game={"keypressed": names.append})
    assert names == ["return", "escape", "f1", "space", "7"]


def test_unknown_or_missing_keys_are_rejected():
    with pytest.raises(ValueError, match="Tecla desconocida"):
        keyboard.is_down("lefty")
    with pytest.raises(TypeError, match="al menos una tecla"):
        keyboard.is_down()
    with pytest.raises(TypeError, match="texto"):
        keyboard.is_down(32)


def test_losing_focus_releases_held_keys(frames):
    """Sin foco no llegan los KEYUP; sin esto la nave seguiría moviéndose sola."""
    import pygame

    released, states = [], []
    frames([[key("left")], [pygame.event.Event(pygame.WINDOWFOCUSLOST)]])
    px.run(game={"keyreleased": released.append,
                 "update": lambda dt: states.append(keyboard.is_down("left"))})
    assert states == [True, False, False]
    assert released == ["left"]
