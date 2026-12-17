# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Cada paso del tutorial de Noche de titanes se ejecuta y hace lo que el texto promete."""

import random
import re
import runpy
from pathlib import Path

from .conftest import key

STEPS = Path(__file__).resolve().parents[1] / "examples" / "tutorial_titanes"
ROOT = STEPS.parents[1]
TUTORIAL = ROOT / "docs" / "tutorial" / "titanes.md"


def run_step(frames, name, events):
    random.seed(3)
    frames(events, dt=1 / 60)
    return runpy.run_path(str(STEPS / name), run_name="__main__")


def test_every_step_file_is_covered():
    assert sorted(p.name for p in STEPS.glob("paso*.py")) == [
        "paso1_moverse.py", "paso2_golpes.py", "paso3_vidas.py", "paso4_maquina.py", "paso5_poderes.py"]


def test_step1_lands_drops_through_a_ledge_and_jumps(frames):
    game = run_step(frames, "paso1_moverse.py", [[]] * 90)
    ledge, floor = game["LEDGES"][0], game["FLOOR"]
    assert game["robot"]["on_ground"] and game["robot"]["rect"].bottom == ledge.top  # cae sobre la fina
    game = run_step(frames, "paso1_moverse.py", [*[[]] * 90, [key("s")], *[[]] * 40, [key("s", down=False)]])
    assert game["robot"]["rect"].bottom == floor.top  # bajó al suelo
    game = run_step(frames, "paso1_moverse.py", [*[[]] * 90, [key("w")], *[[]] * 10])
    assert game["robot"]["rect"].bottom < ledge.top - 50


def test_step2_a_hit_raises_the_percent_and_throws(frames):
    game = run_step(frames, "paso2_golpes.py", [[]] * 60)["action"].__globals__
    orange, blue = game["robots"]
    orange["rect"].x, blue["rect"].x = 280, 300
    orange["facing"] = 1
    for robot in (orange, blue):
        robot["rect"].y = game["FLOOR"].top - 28
    game["action"](0, "light")
    for _ in range(10):
        game["update"](1 / 60)
    assert blue["percent"] == 4 and blue["vx"] > 0 and blue["hitstun"] > 0


def test_step3_and_4_the_machine_beats_an_idle_player(frames):
    game = run_step(frames, "paso4_maquina.py", [[]] * 60 * 60)
    assert game["state"] == "over" and game["winner"] == 1
    assert game["robots"][1]["stocks"] == game["STOCKS"]  # nunca se cayó sola


def test_step3_losing_every_life_ends_the_fight(frames):
    game = run_step(frames, "paso3_vidas.py", [[]] * 2)["lose_stock"].__globals__
    for _ in range(game["STOCKS"]):
        game["lose_stock"](game["robots"][0])
    assert game["state"] == "over" and game["winner"] == 1


def test_step5_every_titan_uses_its_power(frames):
    for kind, power in enumerate(("dash", "shock", "pound", "spin")):
        game = run_step(frames, "paso5_poderes.py", [[]] * 2)["new_game"].__globals__
        game["picks"][:] = [kind, 0]
        game["new_game"]()
        orange, other = game["robots"]
        for robot in game["robots"]:
            robot["rect"].y, robot["on_ground"], robot["respawn"] = 242, True, 0
        orange["rect"].x, other["rect"].x = 280, 300 if power != "spin" else 280
        if power == "spin":
            other["rect"].y -= 20
        game["use_power"](orange)
        assert orange["power"]["name"] == power and orange["cool"] > 0
        for _ in range(60):
            game["update"](1 / 60)
        assert other["percent"] > 0, power


def test_tutorial_code_matches_the_real_programs():
    """Cada línea de código del tutorial existe en un paso o en el juego final."""
    tutorial = TUTORIAL.read_text(encoding="utf-8")
    sources = [*STEPS.glob("paso*.py"), ROOT / "games" / "robots" / "main.py"]
    known = {line.rstrip() for path in sources
             for line in path.read_text(encoding="utf-8").splitlines()}
    blocks = re.findall(r"```python\n(.*?)```", tutorial, re.S)
    assert len(blocks) > 15
    missing = [line for block in blocks for line in block.splitlines()
               if line.strip() and line.rstrip() not in known]
    assert missing == []


def test_tutorial_links_point_to_existing_files():
    tutorial = TUTORIAL.read_text(encoding="utf-8")
    for target in re.findall(r"\]\(([^)#]+)\)", tutorial):
        if not target.startswith("http"):
            assert (TUTORIAL.parent / target).resolve().exists(), target
