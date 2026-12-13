# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Guía de escenas (P05-05): el ejemplo funciona y el texto coincide con el código."""

import re
import runpy
import sys
from pathlib import Path

import pygame
import pytest

import pypex as px
from pypex import cli, core

from .conftest import key

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples" / "escenas"
GUIDE = ROOT / "docs" / "tutorial" / "escenas.md"
NAMES = ("titulo", "juego", "pausa", "resultado", "estado")


@pytest.fixture
def example(monkeypatch):
    """El ejemplo usa nombres de archivo que también usa Fortín: se aíslan."""
    for name in NAMES:
        monkeypatch.delitem(sys.modules, name, raising=False)
    monkeypatch.syspath_prepend(str(EXAMPLE))
    yield
    for name in NAMES:
        sys.modules.pop(name, None)
    core._options = core._Options()


def test_the_example_runs_with_the_command(example):
    assert cli.main(["run", str(EXAMPLE), "--headless", "--frames", "30"]) == 0


def test_the_example_plays_title_game_pause_and_result(example, frames):
    seconds = 20 / 0.1
    events = [[key("return")], [key("right")], *[[]] * 5, [key("escape")], *[[]] * 50,
              [key("escape")], *[[]] * int(seconds), [], []]
    frames(events, dt=0.1)
    runpy.run_path(str(EXAMPLE / "main.py"), run_name="__main__")
    juego, resultado, estado = (sys.modules[name] for name in ("juego", "resultado", "estado"))
    # La partida terminó a pesar de los 50 fotogramas de pausa, y el
    # resultado y el récord compartido recibieron sus monedas.
    assert juego.time_left <= 0
    assert resultado.final == juego.points == estado.record


def test_pause_freezes_the_game_below_and_keeps_drawing_it(example, frames):
    shots = []

    def load():
        px.scene.switch(sys.modules["titulo"])

    import titulo  # noqa: F401 - del ejemplo, gracias a la ayuda «example»
    import juego
    import pausa

    frames([[key("return")], [], [key("escape")], *[[]] * 30], dt=0.1)
    original_draw = pausa.draw

    def draw_and_capture():
        original_draw()
        shots.append((juego.time_left, px.graphics.get_surface().get_at((int(juego.x) + 12, int(juego.y) + 12))))

    pausa.draw = draw_and_capture
    try:
        px.run(game={"load": load}, root=EXAMPLE)
    finally:
        pausa.draw = original_draw
    times = {time for time, _ in shots}
    assert len(shots) >= 30 and len(times) == 1          # congelada
    color = shots[-1][1]
    assert color != (0, 0, 0, 255) and color.b > color.r  # el jugador azul, bajo el velo


def code_lines(text):
    for block in re.findall(r"```python\n(.*?)```", text, re.S):
        for line in block.splitlines():
            if line.strip():
                yield line.rstrip()


def test_every_code_line_of_the_guide_exists_in_the_real_code():
    sources = [*EXAMPLE.glob("*.py"), *(ROOT / "games" / "defense").glob("*.py"),
               ROOT / "examples" / "tutorial_fortin" / "paso7_juego.py"]
    real = {line.rstrip() for path in sources for line in path.read_text().splitlines()}
    missing = [line for line in code_lines(GUIDE.read_text()) if line not in real]
    assert missing == []


def test_guide_links_point_to_existing_files():
    for target in re.findall(r"\]\(([^)#]+)\)", GUIDE.read_text()):
        assert (GUIDE.parent / target).resolve().exists(), target


def test_doctor_checks_every_scene_of_the_example(capsys):
    assert cli.main(["doctor", str(EXAMPLE)]) == 0
    out = capsys.readouterr().out
    for name in ("titulo", "juego", "pausa", "resultado"):
        assert f"escenas/{name}.py" in out
    assert pygame.get_init() is False
