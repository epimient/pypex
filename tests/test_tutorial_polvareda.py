# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Cada paso del tutorial de Polvareda se ejecuta y hace lo que el texto promete."""

import math
import re
import runpy
from pathlib import Path

import pytest

pytest.importorskip("pymunk")

from .conftest import key  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
STEPS = ROOT / "examples" / "tutorial_polvareda"
TUTORIAL = ROOT / "docs" / "tutorial" / "polvareda.md"
DT = 1 / 60


def run_step(frames, name, events=([], [])):
    """Ejecuta el paso y devuelve sus variables, las de verdad y no una copia."""
    frames(list(events), dt=DT)
    return runpy.run_path(str(STEPS / name), run_name="__main__")["load"].__globals__


def hold(monkeypatch, game):
    held = set()
    monkeypatch.setattr(game["px"].keyboard, "is_down", lambda *keys: any(name in held for name in keys))
    return held


def update(game, seconds):
    for _ in range(round(seconds / DT)):
        game["update"](DT)


def test_every_step_file_is_covered():
    assert sorted(p.name for p in STEPS.glob("paso*.py")) == [
        "paso1_pista.py", "paso2_moto.py", "paso3_salto.py", "paso4_carrera.py"]


def test_step1_the_arrows_push_the_wheel_and_the_track_has_ends(frames, monkeypatch):
    game = run_step(frames, "paso1_pista.py", [[]] * 30 + [[key("right")]] + [[]] * 60)
    assert game["wheel"].get_position()[0] > 400
    held = hold(monkeypatch, game)
    held.add("left")
    update(game, 5)
    assert 0 < game["wheel"].get_position()[0] < 60


def test_step2_the_bike_rests_accelerates_and_rears_up(frames, monkeypatch):
    game = run_step(frames, "paso2_moto.py")
    held = hold(monkeypatch, game)
    update(game, 1)
    assert abs(game["bike"]["frame"].get_angle()) < 0.1  # la suspensión la sostiene
    held.add("up")
    update(game, 1)
    assert game["bike"]["frame"].get_position()[0] > 450
    upright = []
    for _ in range(round(9 / DT)):
        game["update"](DT)
        upright.append(math.cos(game["bike"]["frame"].get_angle()))
    assert min(upright) < math.cos(math.radians(50))  # se encabrita: nadie la equilibra


def test_step3_jump_tap_and_fall(frames, monkeypatch):
    game = run_step(frames, "paso3_salto.py")
    held, bike = hold(monkeypatch, game), game["bike"]
    update(game, 1)
    start = bike["frame"].get_position()[1]
    held.add("space")
    update(game, game["CHARGE_TIME"])
    held.clear()
    update(game, 0.3)
    assert start - bike["frame"].get_position()[1] > 45 and not game["on_ground"](bike)
    before = bike["frame"].get_angle()
    held.add("left")
    update(game, 0.1)
    held.clear()
    update(game, 0.1)
    assert 3 < math.degrees(before - bike["frame"].get_angle()) < 35
    update(game, 2)
    bike["fallen"] = game["FALL_TIME"]
    old = bike["frame"]
    update(game, game["FALL_TIME"] + 0.5)
    assert bike["fallen"] == 0 and bike["frame"] is not old and game["on_ground"](bike)


def test_step4_the_rivals_finish_and_throttle_alone_comes_last(frames, monkeypatch):
    game = run_step(frames, "paso4_carrera.py")
    held = hold(monkeypatch, game)
    held.add("up")
    game["start_race"]()
    update(game, 45)
    times = [bike["time"] for bike in game["bikes"]]
    where = [(round(bike["frame"].get_position()[0]), round(bike["frame"].get_position()[1]),
              round(math.degrees(bike["frame"].get_angle())), bike["fallen"], bike["stuck"]) for bike in game["bikes"]]
    assert None not in times, f"meta en {game['finish_x']()}: {where}"
    assert game["ranking"]()[-1] is game["bikes"][0]
    assert max(times[1:]) < 25
    assert game["bikes"][0]["frame"].get_position()[0] < len(game["ground"]) * game["GAP"]


def test_step3_a_bike_under_the_track_or_wedged_is_put_back_on_it(frames, monkeypatch):
    game = run_step(frames, "paso3_salto.py")
    held, bike = hold(monkeypatch, game), game["bike"]
    update(game, 1)
    for body in bike["parts"]:  # bajo la pista, como si se hubiera colado
        body.set_position(body.get_position()[0], body.get_position()[1] + 200)
    old = bike["frame"]
    game["update"](DT)
    assert bike["frame"] is not old and bike["frame"].get_position()[1] < game["height_at"](game["ground"], 300)
    held.add("up")
    wall_y = game["height_at"](game["ground"], 420) - 150
    wall = game["px"].physics.new_body(bike["world"], 420, wall_y, "static")  # un muro sobre la pista: no avanza
    game["px"].physics.new_rectangle(wall, 6, 400)
    update(game, 5)  # 2,5 s parada contra el muro y la monta un poco más allá
    assert bike["frame"].get_position()[0] > 423  # al otro lado del muro


def test_tutorial_code_matches_the_real_programs():
    """Cada línea de código del tutorial existe en un paso o en el juego final."""
    sources = [*STEPS.glob("paso*.py"), *(ROOT / "games" / "motocross").glob("*.py")]
    known = {line.rstrip() for path in sources for line in path.read_text(encoding="utf-8").splitlines()}
    blocks = re.findall(r"```python\n(.*?)```", TUTORIAL.read_text(encoding="utf-8"), re.S)
    assert len(blocks) > 20
    assert [line for block in blocks for line in block.splitlines()
            if line.strip() and line.rstrip() not in known] == []


def test_tutorial_links_point_to_existing_files():
    for target in re.findall(r"\]\(([^)#]+)\)", TUTORIAL.read_text(encoding="utf-8")):
        if not target.startswith("http"):
            assert (TUTORIAL.parent / target).resolve().exists(), target
