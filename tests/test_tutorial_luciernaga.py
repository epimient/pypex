# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Cada paso del tutorial de Luciérnaga se ejecuta y hace lo que el texto promete."""

import re
import runpy
from pathlib import Path

import pytest

pytest.importorskip("pymunk")

from .conftest import key  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
STEPS = ROOT / "examples" / "tutorial_luciernaga"
TUTORIAL = ROOT / "docs" / "tutorial" / "luciernaga.md"
NAMES = ["paso1_mesa.py", "paso2_hojas.py", "paso3_rebotes.py", "paso4_flores.py"]
DT = 1 / 60


def run_step(frames, name, events):
    """Ejecuta el paso y devuelve sus variables, las de verdad y no una copia."""
    frames(events, dt=DT)
    return runpy.run_path(str(STEPS / name), run_name="__main__")["load"].__globals__


def update(game, seconds):
    for _ in range(round(seconds / DT)):
        game["update"](DT)


def test_every_step_file_is_covered():
    assert sorted(p.name for p in STEPS.glob("paso*.py")) == NAMES


@pytest.mark.parametrize("name", NAMES)
def test_holding_space_launches_out_of_the_lane(frames, name):
    launch = [[]] * 30 + [[key("space")]] + [[]] * 70 + [[key("space", down=False)]] + [[]] * 80
    game = run_step(frames, name, launch)
    assert game["flies"][0].get_position()[0] < game["LANE"]


def test_step2_a_leaf_swings_and_hits_the_ball(frames):
    up = [[]] * 2 + [[key("left")]] + [[]] * 20
    game = run_step(frames, "paso2_hojas.py", up)
    assert game["leaves"]["left"].get_angle() == pytest.approx(game["LEAVES"]["left"][3], abs=0.02)
    assert game["leaves"]["right"].get_angle() == pytest.approx(game["LEAVES"]["right"][2], abs=0.02)


def test_step3_mushrooms_score_and_the_third_fall_ends_the_game(frames, monkeypatch):
    game = run_step(frames, "paso3_rebotes.py", [[]] * 2)
    monkeypatch.setattr(game["px"].keyboard, "is_down", lambda *keys: False)
    x, y = game["MUSHROOMS"][2]
    game["flies"][0].set_position(x, y - 70)
    update(game, 0.5)
    assert game["score"] >= 50
    for left in (2, 1, 0):
        game["flies"][0].set_position(249, 800)
        game["update"](DT)
        assert game["balls"] == left
    game["keypressed"]("return")
    assert (game["balls"], game["score"], len(game["flies"])) == (3, 0, 1)


def test_step4_all_the_flowers_bring_another_firefly_and_the_mill_turns_in_place(frames, monkeypatch):
    game = run_step(frames, "paso4_flores.py", [[]] * 2)
    monkeypatch.setattr(game["px"].keyboard, "is_down", lambda *keys: False)
    body = game["flies"][0]
    for number in range(len(game["FLOWERS"])):
        game["hit"](("flower", number), body)
    assert game["score"] == 1600 and len(game["flies"]) == 2 and not any(game["bloomed"])
    body.set_position(game["MILL"][0] + 22, 120)
    update(game, 1)
    assert game["mill"].get_angle() != 0
    assert game["mill"].get_position() == pytest.approx(game["MILL"], abs=2)


def test_tutorial_code_matches_the_real_programs():
    """Cada línea de código del tutorial existe en un paso o en el juego final."""
    sources = [*STEPS.glob("paso*.py"), ROOT / "games" / "pinball" / "main.py"]
    known = {line.rstrip() for path in sources for line in path.read_text(encoding="utf-8").splitlines()}
    blocks = re.findall(r"```python\n(.*?)```", TUTORIAL.read_text(encoding="utf-8"), re.S)
    assert len(blocks) > 20
    assert [line for block in blocks for line in block.splitlines()
            if line.strip() and line.rstrip() not in known] == []


def test_tutorial_links_point_to_existing_files():
    for target in re.findall(r"\]\(([^)#]+)\)", TUTORIAL.read_text(encoding="utf-8")):
        if not target.startswith("http"):
            assert (TUTORIAL.parent / target).resolve().exists(), target
