# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Cada paso del tutorial de The Blood Hunt se ejecuta y hace lo que el texto promete."""

import math
import random
import re
import runpy
from pathlib import Path

import pytest

import pypex as px

from .conftest import key

STEPS = Path(__file__).resolve().parents[1] / "examples" / "tutorial_blood"
ROOT = STEPS.parents[1]
TUTORIAL = ROOT / "docs" / "tutorial" / "blood.md"
NAMES = ["paso1_cazador.py", "paso2_horda.py", "paso3_armas.py", "paso4_rachas.py", "paso5_mejoras.py",
         "paso6_noche.py"]


def run_step(frames, name, events):
    random.seed(3)
    frames(events, dt=1 / 60)
    return runpy.run_path(str(STEPS / name), run_name="__main__")["load"].__globals__


def test_every_step_file_is_covered():
    assert sorted(p.name for p in STEPS.glob("paso*.py")) == NAMES


def test_every_step_runs_and_draws(frames):
    for name in NAMES:
        game = run_step(frames, name, [[]] * 30)
        assert game["hunter"]["x"] == game["MAP_W"] / 2, name


def test_step1_walks_diagonally_at_the_same_speed_and_the_camera_stays_inside(frames):
    game = run_step(frames, "paso1_cazador.py", [[key("d")], *[[]] * 59, [key("d", down=False)]])
    assert game["hunter"]["x"] - game["MAP_W"] / 2 == pytest.approx(game["HUNTER"]["speed"], abs=2)
    game["hunter"].update(x=5.0, y=5.0)
    game["follow_camera"]()
    assert game["camera"] == [0, 0]
    game["hunter"].update(x=5000.0, y=5000.0)
    game["follow_camera"]()
    assert game["camera"] == [game["MAP_W"] - game["WIDTH"], game["MAP_H"] - game["HEIGHT"]]


def test_step2_the_horde_grows_and_kills_an_idle_hunter(frames):
    game = run_step(frames, "paso2_horda.py", [[]] * 60 * 60)
    assert game["run"]["state"] == "over" and game["hunter"]["health"] == 0
    assert len(game["enemies"]) > 20
    for enemy in game["enemies"]:  # nadie sale de la nada a la vista
        assert 0 <= enemy["x"] <= game["MAP_W"] and 0 <= enemy["y"] <= game["MAP_H"]


def test_step3_the_sword_hits_in_front_and_not_behind(frames):
    game = run_step(frames, "paso3_armas.py", [[]] * 2)
    h = game["hunter"]
    front = {"x": h["x"] + 25, "y": h["y"] + 6, "health": 22, "flash": 0.0, "kx": 0.0, "ky": 0.0, "speed": 40}
    back = {**front, "x": h["x"] - 25}
    game["enemies"][:] = [front, back]
    h["aim"] = 0.0
    game["swing"]()
    assert front["health"] < 22 and front["flash"] > 0 and front["kx"] > 0
    assert back["health"] == 22
    game["swing"]()  # 15 + 15 > 22: cae
    assert game["run"]["kills"] == 1


def test_step3_a_bolt_flies_and_stops_in_the_first_creature(frames):
    game = run_step(frames, "paso3_armas.py", [[]] * 2)
    h = game["hunter"]
    target = {"x": h["x"] + 100, "y": h["y"] - 2, "health": 50, "flash": 0.0, "kx": 0.0, "ky": 0.0, "speed": 0}
    game["enemies"][:] = [target]
    h["aim"] = 0.0
    game["shoot"]()
    for _ in range(30):
        game["update_bolts"](1 / 60)
    assert target["health"] == 30 and game["bolts"] == []


def test_step4_a_combo_multiplies_points_and_breaks_after_four_seconds(frames):
    game = run_step(frames, "paso4_rachas.py", [[]] * 2)
    enemy = {"x": 0, "y": 0}
    for _ in range(10):
        game["kill"](enemy)
    assert game["combo"]["count"] == 10 and game["multiplier"]() == 1.5
    assert game["run"]["banner"] == "SED DE JUSTICIA"
    assert game["run"]["score"] == 4 * 10 + 5 * 12 + 15  # ×1 las 4 primeras, ×1,2 de la 5.ª a la 9.ª, ×1,5 la 10.ª
    game["update_combo"](4.1)
    assert game["combo"]["count"] == 0 and game["multiplier"]() == 1.0 and game["run"]["score"] == 115


def test_step5_gems_level_up_and_an_upgrade_pauses_the_hunt(frames):
    game = run_step(frames, "paso5_mejoras.py", [[]] * 2)
    h = game["hunter"]
    game["gems"][:] = [{"x": h["x"] + 3, "y": h["y"] - 6, "xp": 5}]
    game["update_gems"](1 / 60)
    assert h["level"] == 2 and game["run"]["state"] == "upgrade" and len(game["run"]["choices"]) == 3
    time = game["run"]["time"]
    game["update"](1.0)
    assert game["run"]["time"] == time  # el mundo se queda quieto
    game["run"]["choices"][0] = "vigor"
    game["keypressed"]("1")
    assert game["run"]["state"] == "hunt" and h["max_health"] == 120
    h["upgrades"]["double"] = 2
    game["shoot"]()
    assert len(game["bolts"]) == 3


def test_step6_the_blood_moon_rises_doubles_points_and_tints_the_night(frames):
    game = run_step(frames, "paso6_noche.py", [[]] * 2)
    colors = []

    def scenario():
        game["load"]()
        game["draw"]()
        colors.append(px.graphics.get_surface().get_at((5, 340)))  # lejos de toda luz
        game["run"]["time"] = game["MOON"]["first"]
        game["update_moon"](1 / 60)
        assert game["run"]["moon"] == game["MOON"]["length"] and game["run"]["banner"] == "LUNA DE SANGRE"
        game["kill"]({"x": 0, "y": 0})
        assert game["run"]["score"] == 20  # 10 × 2 por la Luna
        game["draw"]()
        colors.append(px.graphics.get_surface().get_at((5, 340)))
        assert math.isfinite(game["hunter"]["aim"])
        px.quit()

    frames([[]])
    px.run(game={"load": scenario}, root=STEPS)
    night, moon = colors
    assert night.b > night.r and moon.r > moon.b  # azul de noche, rojo de Luna


def test_tutorial_code_matches_the_real_programs():
    """Cada línea de código del tutorial existe en un paso o en el juego final."""
    tutorial = TUTORIAL.read_text(encoding="utf-8")
    sources = [*STEPS.glob("paso*.py"), *(ROOT / "games" / "blood").glob("*.py")]
    known = {line.strip() for path in sources for line in path.read_text(encoding="utf-8").splitlines()}
    blocks = re.findall(r"```python\n(.*?)```", tutorial, re.S)
    assert len(blocks) > 25
    missing = [line for block in blocks for line in block.splitlines()
               if line.strip() and line.strip() not in known]
    assert missing == []


def test_tutorial_links_point_to_existing_files():
    tutorial = TUTORIAL.read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)#]+)\)", tutorial):
        if not target.startswith("http"):
            assert (TUTORIAL.parent / target).resolve().exists(), target
