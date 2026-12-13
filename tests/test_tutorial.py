# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Cada paso del tutorial se ejecuta y hace lo que el texto promete."""

import runpy
from pathlib import Path

import pytest

from pypex import cli

from .conftest import key

STEPS = Path(__file__).resolve().parents[1] / "examples" / "tutorial"


def run_step(frames, name, events, dt=0.1):
    """Ejecuta un paso como lo haría ``python pasoN.py`` y devuelve sus globales."""
    frames(events, dt=dt)
    return runpy.run_path(str(STEPS / name), run_name="__main__")


def test_every_step_file_is_covered():
    assert sorted(p.name for p in STEPS.glob("paso*.py")) == [
        "paso1_hola.py",
        "paso2_mover.py",
        "paso3_disparar.py",
        "paso4_imagenes.py",
        "paso5_enemigos.py",
        "paso6_choques.py",
        "paso7_pantallas.py",
    ]


def test_step1_opens_and_closes():
    """Desde 0.4 basta el comando: sin pantalla, dos fotogramas y cerrar (P04-05)."""
    assert cli.main(["run", str(STEPS / "paso1_hola.py"), "--headless", "--frames", "2"]) == 0


def test_step2_moves_and_stays_on_screen(frames):
    game = run_step(frames, "paso2_mover.py", [[key("right")], *[[]] * 30])
    assert game["player"]["x"] == 640 - 32


@pytest.mark.parametrize("name", ["paso3_disparar.py", "paso4_imagenes.py"])
def test_steps_3_and_4_keep_a_single_bullet(frames, name):
    game = run_step(frames, name, [[key("space")], [], []])
    assert game["bullet"] is not None and game["bullet"]["y"] < 424


def test_step5_formation_moves_and_drops(frames):
    game = run_step(frames, "paso5_enemigos.py", [[]] * 40, dt=0.1)
    assert len(game["enemies"]) == 32
    assert game["enemies"][0]["y"] > 80  # tocó el borde y bajó


def test_step6_shooting_scores(frames):
    game = run_step(frames, "paso6_choques.py", [[key("space")], *[[]] * 20], dt=0.05)
    assert game["score"] > 0 and len(game["enemies"]) < 32


def test_step7_screens_flow(frames):
    events = [[], [key("space")], [key("space", down=False)], [key("escape")]]
    game = run_step(frames, "paso7_pantallas.py", events)
    assert game["state"] == "play"
    live = game["finish"].__globals__  # run_path devuelve una copia; esta es la real
    live["finish"](victory=False)
    assert live["state"] == "result" and live["won"] is False
    live["keypressed"]("space")  # demasiado pronto: se ignora
    assert live["state"] == "result"
    live["update"](1.0)
    live["keypressed"]("space")
    assert live["state"] == "play"


def test_tutorial_code_matches_the_real_programs():
    """Cada línea de código del tutorial existe en un paso o en el juego final."""
    import re

    root = STEPS.parents[1]
    tutorial = (root / "docs" / "tutorial" / "README.md").read_text()
    sources = [*STEPS.glob("paso*.py"), root / "games" / "invaders" / "main.py"]
    known = {line.rstrip() for path in sources for line in path.read_text().splitlines()}
    blocks = [
        block for block in re.findall(r"```python\n(.*?)```", tutorial, re.S)
        # Los ejemplos ilustrativos se marcan así y no se comparan.
        if not block.startswith("# Ejemplo aparte")
    ]
    assert len(blocks) > 20
    missing = [
        line for block in blocks for line in block.splitlines()
        if line.strip() and line.rstrip() not in known
    ]
    assert missing == []
