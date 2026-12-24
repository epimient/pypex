# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Los tres juegos de ejemplo con mando (desde 0.7), con eventos simulados."""

import pygame
import pytest

import pypex as px
from games.invaders import main as invaders
from games.platformer import main as brinco
from pypex import gamepad

from .conftest import DEFENSE, defense, playing


@pytest.fixture(autouse=True)
def fake_devices(monkeypatch):
    monkeypatch.setattr(gamepad, "_open_device", lambda index: 100 + index)


def added():
    return pygame.event.Event(pygame.CONTROLLERDEVICEADDED, device_index=0)


def button(name, down=True):
    code = getattr(pygame, f"CONTROLLER_BUTTON_{name}")
    kind = pygame.CONTROLLERBUTTONDOWN if down else pygame.CONTROLLERBUTTONUP
    return pygame.event.Event(kind, instance_id=100, button=code)


def stick(axis, value):
    code = getattr(pygame, f"CONTROLLER_AXIS_{axis}")
    return pygame.event.Event(pygame.CONTROLLERAXISMOTION, instance_id=100, axis=code, value=value)


def test_invaders_starts_moves_and_fires_with_a_gamepad(frames):
    seen = []

    def update(dt):
        invaders.update(dt)
        if invaders.state == "play":
            seen.append((invaders.player["x"], invaders.bullet is not None))

    invaders.state = "start"
    frames([[added(), button("A")], [button("A", down=False)], [stick("LEFTX", 32767)], [], [button("A")], []])
    px.run(game={**vars(invaders), "update": update})
    assert invaders.state == "play"
    assert seen[-1][0] > seen[0][0]  # la palanca a la derecha la movió
    assert seen[-1][1]  # A pulsado dispara


def test_brinco_jumps_and_cuts_the_jump_with_a(frames):
    speeds = []

    def update(dt):
        brinco.update(dt)
        speeds.append(brinco.player["vy"])

    frames([[added()], [button("A")], [], [button("A", down=False)], []], dt=1 / 60)
    px.run(game=playing(brinco, update=update))
    jump = speeds[1]
    assert jump == pytest.approx(-brinco.JUMP_SPEED + brinco.GRAVITY / 60, abs=30)
    # Al soltar A mientras sube, la velocidad se corta a la mitad.
    assert speeds[3] == pytest.approx(speeds[2] * brinco.JUMP_CUT, abs=30)


def test_brinco_runs_with_the_dpad(frames):
    xs = []

    def update(dt):
        brinco.update(dt)
        xs.append(brinco.player["box"].x)

    frames([[added(), button("DPAD_LEFT")], [], [], []])
    px.run(game=playing(brinco, update=update))
    assert xs[-1] < xs[0]


def test_fortin_cursor_and_a_press_the_play_button(frames):
    main = defense("main")
    interfaz = defense("interfaz")
    partida = defense("partida")
    interfaz.cursor = None  # el de otra prueba: fuera de una partida no se puede mover el puntero
    interfaz.use_mouse()
    seen = []

    def update(dt):
        main.update(dt)
        seen.append((px.scene.current(), interfaz.pointer(), px.mouse.is_visible()))

    # El botón «Jugar» está en (240, 260)-(400, 304). Desde (0, 0), la palanca
    # en diagonal lleva el cursor hasta él; A lo pulsa y lo suelta.
    to_button = [[stick("LEFTX", 32767), stick("LEFTY", 32767)]] + [[]] * 40
    stop = [[stick("LEFTX", 0), stick("LEFTY", 0)]]
    frames([[added()]] + to_button + stop + [[button("A")], [button("A", down=False)], []], dt=1 / 60)
    px.run(game={**vars(main), "update": update}, root=DEFENSE)
    x, y = seen[-3][1]
    assert 240 <= x <= 400 and 260 <= y <= 304, (x, y)
    assert seen[-1][0] is partida
    assert seen[0][2] and not seen[-1][2]  # con el mando, el puntero del sistema se oculta


def test_fortin_shortcuts_in_play(frames):
    main = defense("main")
    estado = defense("estado")
    partida = defense("partida")
    pausa = defense("pausa")
    seen = []

    def load():
        main.load()
        estado.new_game()
        px.scene.switch(partida, 1)

    def update(dt):
        seen.append((partida.chosen, px.scene.current()))

    frames([[added(), button("RIGHTSHOULDER")], [button("START")], [button("START")], []])
    px.run(game={**vars(main), "load": load, "update": update}, root=DEFENSE)
    assert seen[0] == ("bombarda", partida)
    assert seen[1][1] is pausa
    assert seen[2][1] is partida


def test_fortin_mouse_takes_over_where_the_gamepad_arrow_was(frames, monkeypatch):
    """Desde 0.15: al volver al ratón, el puntero aparece en la flecha, sin saltar."""
    main = defense("main")
    interfaz = defense("interfaz")
    interfaz.cursor = None  # el de otra prueba: fuera de una partida no se puede mover el puntero
    interfaz.use_mouse()
    warped = []
    monkeypatch.setattr(pygame.mouse, "set_pos", lambda *args: warped.append(args))
    seen = []

    def update(dt):
        main.update(dt)
        seen.append((interfaz.cursor, px.mouse.get_position(), px.mouse.is_visible()))

    motion = pygame.event.Event(pygame.MOUSEMOTION, pos=(5, 5), rel=(5, 5), buttons=(0, 0, 0))
    frames([[added()], [stick("LEFTX", 32767)], [], [stick("LEFTX", 0)], [motion], [], []], dt=1 / 60)
    px.run(game={**vars(main), "update": update}, root=DEFENSE)
    arrow = seen[3][0]
    assert arrow is not None and not seen[3][2]  # mandaba el mando
    assert seen[-1][0] is None and seen[-1][2]  # manda el ratón, a la vista
    assert warped == [tuple(round(v) for v in arrow)] and seen[-1][1] == tuple(int(v) for v in arrow)
