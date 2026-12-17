# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""F11 pone y quita la pantalla completa en los juegos de ejemplo (desde 0.8)."""

import pytest

import pypex as px
from games.invaders import main as invaders
from games.platformer import main as brinco

from .conftest import DEFENSE, defense, key


def toggles(frames, game, root=None):
    seen = []

    def update(dt):
        game.get("update", lambda dt: None)(dt)
        seen.append(px.window.get_fullscreen())

    frames([[], [key("f11")], [key("f11", down=False)], [key("f11")], []], dt=1 / 60)
    px.run(game={**game, "update": update}, root=root)
    return seen


def test_invaders_and_brinco(frames):
    invaders.state, brinco.state = "start", "title"
    for game in (invaders, brinco):
        assert toggles(frames, vars(game))[:4] == [False, True, True, False]


def test_fortin_in_any_scene(frames):
    main = defense("main")
    assert toggles(frames, vars(main), root=DEFENSE)[:4] == [False, True, True, False]


def test_derribo(frames):
    pytest.importorskip("pymunk")
    from games.demolition import main as derribo

    derribo.state = "start"
    assert toggles(frames, vars(derribo))[:4] == [False, True, True, False]


def test_robots(frames):
    from games.robots import main as robots

    robots.state = "title"
    assert toggles(frames, vars(robots))[:4] == [False, True, True, False]
