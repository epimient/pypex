# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Cada paso del tutorial de Derribo se ejecuta y hace lo que el texto promete."""

import re
import runpy
from pathlib import Path

import pytest

pytest.importorskip("pymunk")

import pygame  # noqa: E402

STEPS = Path(__file__).resolve().parents[1] / "examples" / "tutorial_derribo"
ROOT = STEPS.parents[1]


def run_step(frames, name, events):
    frames(events, dt=1 / 60)
    return runpy.run_path(str(STEPS / name), run_name="__main__")


def mouse(kind, x, y):
    if kind == "move":
        return pygame.event.Event(pygame.MOUSEMOTION, pos=(x, y), rel=(0, 0), buttons=(0, 0, 0))
    down = pygame.MOUSEBUTTONDOWN if kind == "down" else pygame.MOUSEBUTTONUP
    return pygame.event.Event(down, pos=(x, y), button=1)


def test_every_step_file_is_covered():
    assert sorted(p.name for p in STEPS.glob("paso*.py")) == [
        "paso1_mundo.py", "paso2_torre.py", "paso3_honda.py", "paso4_dianas.py"]


def test_step1_boxes_fall_and_rest_on_the_ground(frames):
    game = run_step(frames, "paso1_mundo.py", [[]] * 240)
    assert all(body.position.y < game["GROUND"] and body.velocity.length < 5
               for body in game["boxes"])
    assert max(body.position.y for body in game["boxes"]) > game["GROUND"] - game["CELL"]


def test_step2_tower_stands(frames):
    game = run_step(frames, "paso2_torre.py", [[]] * 240)
    assert len(game["boxes"]) == 18 and len(game["targets"]) == 4
    assert {round(s.body.position.y) for s in game["targets"]} <= {320, 321, 322, 400, 401, 402}


def test_step3_and_4_a_shot_flies_and_breaks_targets(frames):
    x, y = 160 - 95, 380 + 55
    shot = [[mouse("move", 160, 380), mouse("down", 160, 380)], [mouse("move", x, y)],
            [mouse("up", x, y)]]
    game = run_step(frames, "paso3_honda.py", [*shot, *[[]] * 20])
    assert game["ball"] is not None and game["ball"].velocity.x > 0
    game = run_step(frames, "paso4_dianas.py", [*shot, *[[]] * 400])
    assert game["score"] > 0 and len(game["targets"]) < 4


def test_tutorial_code_matches_the_real_programs():
    """Cada línea de código del tutorial existe en un paso o en el juego final."""
    tutorial = (ROOT / "docs" / "tutorial" / "derribo.md").read_text(encoding="utf-8")
    sources = [*STEPS.glob("paso*.py"), ROOT / "games" / "demolition" / "main.py"]
    known = {line.rstrip() for path in sources
             for line in path.read_text(encoding="utf-8").splitlines()}
    blocks = re.findall(r"```python\n(.*?)```", tutorial, re.S)
    assert len(blocks) > 15
    missing = [line for block in blocks for line in block.splitlines()
               if line.strip() and line.rstrip() not in known]
    assert missing == []


def test_tutorial_links_point_to_existing_files():
    tutorial = (ROOT / "docs" / "tutorial" / "derribo.md").read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)#]+)\)", tutorial):
        if not target.startswith("http"):
            assert (ROOT / "docs" / "tutorial" / target).resolve().exists(), target
