# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Derribo, el juego de ejemplo de física (D-060). Solo con ``[physics]``."""

import pytest

pytest.importorskip("pymunk")

import pygame  # noqa: E402

import pypex as px  # noqa: E402
from games.demolition import main as derribo  # noqa: E402
from pypex import gamepad  # noqa: E402

from .test_gamepad_juegos import added, button, stick  # noqa: E402

# Tensar la honda 95 px a la izquierda y 55 hacia abajo: rompe la diana del nivel 1.
GOOD_SHOT = (derribo.SLING[0] - 95, derribo.SLING[1] + 55)


class Silent:
    """Sonido de mentira para las pruebas que no pasan por load()."""

    def __init__(self):
        self.plays = 0

    def play(self):
        self.plays += 1


@pytest.fixture(autouse=True)
def silent_sounds(monkeypatch):
    sounds = {name: Silent() for name in ("launch", "pop", "knock", "clear")}
    monkeypatch.setattr(derribo, "sounds", sounds, raising=False)
    return sounds


def mouse(kind, x, y):
    if kind == "move":
        return pygame.event.Event(pygame.MOUSEMOTION, pos=(x, y), rel=(0, 0), buttons=(0, 0, 0))
    down = pygame.MOUSEBUTTONDOWN if kind == "down" else pygame.MOUSEBUTTONUP
    return pygame.event.Event(down, pos=(x, y), button=1)


def shot(x, y):
    """Fotogramas de un tiro: pulsar en la honda, arrastrar hasta (x, y) y soltar."""
    return [[mouse("move", *derribo.SLING), mouse("down", *derribo.SLING)],
            [mouse("move", x, y)], [mouse("up", x, y)]]


def play(frames, events):
    frames(events, dt=1 / 60)
    px.run(game=vars(derribo))


@pytest.mark.parametrize("number", range(len(derribo.LEVELS)))
def test_towers_stand_still_until_hit(number):
    """Al empezar, las torres se asientan sin romper ninguna diana."""
    derribo.start_level(number)
    before = len(derribo.targets)
    for _ in range(300):
        derribo.update(1 / 60)
    assert before > 0 and len(derribo.targets) == before and derribo.state == "play"


def test_levels_have_targets_and_boxes():
    derribo.start_level(2)
    assert (len(derribo.boxes), len(derribo.targets)) == (18, 4)


def test_a_good_shot_clears_the_first_level(frames):
    derribo.state = "start"
    click = [mouse("down", 500, 300), mouse("up", 500, 300)]
    play(frames, [click, *shot(*GOOD_SHOT), *[[]] * 300])
    assert derribo.state == "cleared"
    assert derribo.score == 100 + 50 * (derribo.SHOTS - 1)  # la diana y las piedras que sobran


def test_a_click_without_pulling_does_not_shoot(frames):
    derribo.state = "start"
    click = [mouse("down", 500, 300), mouse("up", 500, 300)]
    play(frames, [click, *shot(*derribo.SLING), []])
    assert derribo.ball is None and derribo.shots == derribo.SHOTS


def test_running_out_of_stones_loses():
    derribo.new_game()
    for _ in range(derribo.SHOTS):
        derribo.launch(-20, 0)  # flojo: rueda y se para lejos de la torre
        while derribo.ball is not None:
            derribo.update(1 / 60)
    assert derribo.state == "lost" and derribo.score == 0


def test_sounds_for_launch_break_and_clear(silent_sounds):
    derribo.new_game()
    derribo.launch(-95, 55)
    for _ in range(300):
        derribo.update(1 / 60)
    assert derribo.state == "cleared"
    assert [silent_sounds[n].plays for n in ("launch", "pop", "clear")] == [1, 1, 1]
    assert silent_sounds["knock"].plays >= 1


def test_the_left_stick_aims_and_a_launches(frames, monkeypatch):
    """Con mando: la palanca tensa la honda y A lanza; sin tensar, A no lanza."""
    monkeypatch.setattr(gamepad, "_open_device", lambda index: 100 + index)
    derribo.state = "start"
    seen = []

    def update(dt):
        derribo.update(dt)
        seen.append((derribo.state, derribo.shots, derribo.ball and derribo.ball.velocity.x))

    aim = [stick("LEFTX", -32767), stick("LEFTY", 16000)]
    frames([[added()], [button("A")], [button("A", down=False)],
            [button("A")], [button("A", down=False)],  # palanca en reposo: no lanza
            aim, [button("A")], [button("A", down=False)], []], dt=1 / 60)
    px.run(game={**vars(derribo), "update": update})
    assert seen[2][:2] == ("play", derribo.SHOTS)
    state, shots, speed = seen[-1]
    assert shots == derribo.SHOTS - 1 and speed > 0  # sale hacia la derecha
