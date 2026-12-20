# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Luciérnaga, el pinball hecho con px.physics (D-072). Solo con ``[physics]``."""

import math
import random

import pytest

pytest.importorskip("pymunk")

import pypex as px  # noqa: E402
from games.pinball import main as pinball  # noqa: E402
from pypex import gamepad  # noqa: E402

from .conftest import key  # noqa: E402
from .test_f11_juegos import toggles  # noqa: E402
from .test_gamepad_juegos import added, button  # noqa: E402

DT = 1 / 60


class Silent:
    def play(self):
        pass

    def set_pan(self, pan):
        pass


@pytest.fixture
def held(monkeypatch, tmp_path):
    """Partida nueva sin sonido; ``held`` son las hojas pedidas y "launch"."""
    monkeypatch.setenv("PYPEX_SAVE_DIR", str(tmp_path))
    names = ("leaf", "launch", "mushroom", "flower", "bramble", "garden", "lost")
    monkeypatch.setattr(pinball, "sounds", {name: Silent() for name in names}, raising=False)
    monkeypatch.setattr(pinball, "sparks", px.graphics.new_particle_system(), raising=False)
    monkeypatch.setattr(px.save, "write", lambda name, value: None)
    pinball.record = 0
    pinball.flies.clear()
    pinball.build()
    pinball.new_game()
    keys = set()
    monkeypatch.setattr(px.input, "is_down", lambda action: {"hoja_izquierda": "left", "hoja_derecha": "right",
                                                        "lanzar": "launch"}[action] in keys)
    return keys


def run(seconds, dt=DT):
    for _ in range(round(seconds / dt)):
        pinball.update(dt)


def put(x, y, vx=0, vy=0):
    """La única luciérnaga, en ese sitio."""
    body = pinball.flies[0]["body"]
    body.set_position(x, y)
    body.set_velocity(vx, vy)
    return body


def test_holding_and_releasing_launches_over_the_lane(held):
    run(1)
    assert pinball.in_lane(pinball.flies[0])
    held.add("launch")
    run(1.1)
    assert pinball.charge == 1 and pinball.in_lane(pinball.flies[0])
    held.clear()
    run(1.2)
    assert pinball.rescue > 0 and pinball.flies[0]["body"].get_position()[0] < pinball.LANE


@pytest.mark.parametrize("side", ["left", "right"])
def test_a_leaf_swings_up_and_comes_back(held, side):
    _, _, rest, up = pinball.LEAVES[side]
    held.add(side)
    run(0.2)
    assert pinball.leaves[side].get_angle() == pytest.approx(up, abs=0.02)
    held.clear()
    run(0.2)
    assert pinball.leaves[side].get_angle() == pytest.approx(rest, abs=0.02)


def test_a_leaf_hits_hard_enough_to_reach_the_top(held):
    body = put(205, 620)
    run(0.1)
    held.add("left")
    fastest = 0
    for _ in range(20):
        pinball.update(DT)
        fastest = min(fastest, body.get_velocity()[1])
    assert fastest < -900  # con gravedad 700, sube más de 570 píxeles


@pytest.mark.parametrize("x", [80, 120, 418, 378])
def test_the_guides_lead_to_the_drain_without_getting_stuck(held, x):
    pinball.rescued = True
    put(x, 545 if x in (80, 418) else 575)
    run(4)
    assert pinball.balls == pinball.BALLS - 1


def test_a_mushroom_throws_the_ball_away_and_scores(held):
    x, y = pinball.MUSHROOMS[2]
    body = put(x, y - 70, 0, 100)
    run(0.5)
    assert pinball.score >= 50 and body.get_velocity()[1] < 300


def test_all_the_flowers_give_the_prize_once_and_another_firefly(held):
    body = pinball.flies[0]["body"]
    for number in range(len(pinball.FLOWERS)):
        pinball.hit(("flower", number), body)
        if number == 0:
            pinball.hit(("flower", number), body)  # repetida no cuenta
            assert pinball.score == 100
    assert pinball.score == 600 + 1000
    assert pinball.multiplier == 2 and len(pinball.flies) == 2 and not any(pinball.bloomed)


def test_one_rescue_per_ball_and_then_it_counts(held):
    pinball.rescue = 5
    put(249, 800)
    pinball.update(DT)
    assert pinball.balls == 3 and len(pinball.flies) == 1 and pinball.rescue == 0
    held.add("launch")
    run(0.5)
    held.clear()
    pinball.update(DT)
    assert pinball.rescue == 0  # ya se gastó
    for left in (2, 1, 0):
        put(249, 800)
        pinball.update(DT)
        assert pinball.balls == left
        assert pinball.rescued is False
    assert pinball.state == "over"


def test_the_record_is_kept_at_the_end(held):
    pinball.score, pinball.balls = 1234, 1
    put(249, 800)
    pinball.update(DT)
    assert pinball.state == "over" and pinball.record == 1234 and pinball.new_record


@pytest.mark.parametrize("seed", range(4))
def test_a_whole_game_ends_and_the_ball_never_leaves_the_table(held, monkeypatch, seed):
    """Un jugador automático, con fotogramas de 7 a 50 ms: ninguna pared deja pasar."""
    rng = random.Random(seed)
    random.seed(seed)
    escaped = []
    original = px.physics.new_body(pinball.world, 0, 0, "static").__class__.set_position
    monkeypatch.setattr(type(pinball.mill), "set_position",
                        lambda self, x, y: (escaped.append(self.get_position()), original(self, x, y)))
    elapsed = 0.0
    while pinball.state == "play" and elapsed < 600:
        held.clear()
        if pinball.charge < 0.9:
            held.add("launch")
        for fly in pinball.flies:
            x, y = fly["body"].get_position()
            if 585 < y < 665 and rng.random() < 0.4:
                held.add("left" if x < 249 else "right")
            assert math.hypot(*fly["body"].get_velocity()) < pinball.MAX_SPEED + 600
        dt = rng.choice((1 / 144, 1 / 60, 1 / 60, 1 / 30, 0.05))
        pinball.update(dt)
        elapsed += dt
    assert pinball.state == "over" and pinball.score > 0 and not escaped


def test_keyboard_and_gamepad_start_and_launch(frames, monkeypatch):
    monkeypatch.setattr(gamepad, "_open_device", lambda index: 100 + index)
    for press, release, start in (
        ([key("space")], [key("space", down=False)], []),
        ([button("A")], [button("A", down=False)], [added()]),
    ):
        pinball.state = "title"
        pinball.flies.clear()
        frames([start, press, release, *[[]] * 40, press, *[[]] * 40, release, *[[]] * 10], dt=DT)
        px.run(game=vars(pinball))
        assert pinball.state == "play" and pinball.rescue > 0


def test_f11(frames):
    pinball.state = "title"
    assert toggles(frames, vars(pinball))[:4] == [False, True, True, False]
