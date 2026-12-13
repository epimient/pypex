# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Cada paso del tutorial de Brinco se ejecuta y hace lo que el texto promete."""

import re
import runpy
from pathlib import Path

import pytest

from .conftest import key

STEPS = Path(__file__).resolve().parents[1] / "examples" / "tutorial_brinco"
ROOT = STEPS.parents[1]


def run_step(frames, name, events, dt=1 / 60):
    """Ejecuta un paso como lo haría ``python pasoN.py`` y devuelve sus globales."""
    frames(events, dt=dt)
    return runpy.run_path(str(STEPS / name), run_name="__main__")


def test_every_step_file_is_covered():
    assert sorted(p.name for p in STEPS.glob("paso*.py")) == [
        "paso1_nivel.py",
        "paso2_saltar.py",
        "paso3_camara.py",
        "paso4_animar.py",
        "paso5_monedas.py",
        "paso6_enemigos.py",
    ]


def test_step1_turns_covered_ground_into_dirt(frames):
    game = run_step(frames, "paso1_nivel.py", [[]])
    assert [game["level"].get(18, row) for row in (12, 13, 14)] == ["#", "d", "d"]


@pytest.mark.parametrize("dt", [1 / 60, 0.1])
def test_step2_lands_and_jumps(frames, dt):
    game = run_step(frames, "paso2_saltar.py", [*[[]] * 5, [key("space")]], dt=dt)
    floor = game["level"].cell_rect(2, 13).top
    assert game["player"]["box"].bottom < floor  # en el aire, subiendo


def test_step3_camera_follows_inside_the_level(frames):
    game = run_step(frames, "paso3_camara.py", [[key("right")], *[[]] * 100])
    live = game["camera_x"].__globals__  # run_path devuelve una copia; esta es la real
    box = live["player"]["box"]
    box.x = 900
    assert live["camera_x"]() == 900 + 9 - 320
    box.x = 0
    assert live["camera_x"]() == 0


def test_step4_hero_runs_and_faces_left(frames):
    game = run_step(frames, "paso4_animar.py", [*[[]] * 10, [key("left")], [], []])
    live = game["hero_quad"].__globals__
    assert live["player"]["facing"] == -1
    assert live["hero_frames"].index(live["hero_quad"]()) in (1, 2, 3, 4)


def test_step5_collects_the_first_coins(frames):
    game = run_step(frames, "paso5_monedas.py", [[key("right")], *[[]] * 90])
    assert game["score"] == 20 and game["coins_taken"] == 2
    assert game["level"].find("o") == []  # las monedas salieron del mapa


def test_step6_stomp_and_side_hit(frames):
    game = run_step(frames, "paso6_enemigos.py", [[]] * 3)
    live = game["touch_enemies"].__globals__
    beetle = live["enemies"][0]
    enemy = beetle["box"]
    box = live["player"]["box"]
    box.x, box.y = enemy.x, enemy.y - 26
    live["player"]["previous_bottom"], live["player"]["vy"] = enemy.y - 2, 200.0
    live["touch_enemies"]()
    assert live["enemies"] == [] and live["score"] == 50

    live["enemies"] = [beetle]  # de nuevo con el escarabajo, ahora de lado
    box = live["player"]["box"]
    box.x, box.y = enemy.x - 10, enemy.bottom - box.height
    live["player"]["previous_bottom"] = box.bottom
    live["touch_enemies"]()
    assert live["lives"] == 2


def test_tutorial_code_matches_the_real_programs():
    """Cada línea de código del tutorial existe en un paso o en el juego final."""
    tutorial = (ROOT / "docs" / "tutorial" / "brinco.md").read_text()
    sources = [*STEPS.glob("paso*.py"), ROOT / "games" / "platformer" / "main.py"]
    known = {line.rstrip() for path in sources for line in path.read_text().splitlines()}
    blocks = re.findall(r"```python\n(.*?)```", tutorial, re.S)
    assert len(blocks) > 25
    missing = [
        line for block in blocks for line in block.splitlines()
        if line.strip() and line.rstrip() not in known
    ]
    assert missing == []


def test_tutorial_links_point_to_existing_files():
    tutorial = (ROOT / "docs" / "tutorial" / "brinco.md").read_text()
    base = ROOT / "docs" / "tutorial"
    for target in re.findall(r"\]\(([^)#]+)\)", tutorial):
        assert (base / target).resolve().exists(), target
