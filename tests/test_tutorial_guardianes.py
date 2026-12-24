# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Cada paso del tutorial de Guardianes se ejecuta y hace lo que el texto promete."""

import re
import runpy
from pathlib import Path

import pytest

from .conftest import key

ROOT = Path(__file__).resolve().parents[1]
STEPS = ROOT / "examples" / "tutorial_guardianes"
TUTORIAL = ROOT / "docs" / "tutorial" / "guardianes.md"


def run_step(frames, name, teclas=()):
    """Ejecuta el paso pulsando ``teclas`` y devuelve sus variables, las de verdad."""
    eventos = [[]] + [e for t in teclas for e in ([key(t)], [key(t, down=False)])] + [[]]
    frames(eventos, dt=1 / 60)
    return runpy.run_path(str(STEPS / name), run_name="__main__")["load"].__globals__


def test_every_step_file_is_covered():
    assert sorted(p.name for p in STEPS.glob("paso*.py")) == [
        "paso1_clases.py", "paso2_propiedades.py", "paso3_herencia.py", "paso4_combate.py",
        "paso5_habilidades.py", "paso6_jugadores.py"]


def test_step1_two_objects_and_life_goes_below_zero(frames):
    game = run_step(frames, "paso1_clases.py", ["space"] * 4 + ["return"])
    assert game["mago"].vida == -10  # el problema que arregla el paso 2
    assert game["guerrera"].vida == 95 and game["mensaje"].endswith("−5")


def test_step2_life_stops_at_zero_and_the_fallen_cannot_attack(frames):
    game = run_step(frames, "paso2_propiedades.py", ["space"] * 4 + ["return"])
    assert game["mago"].vida == 0 and not game["mago"].vivo
    assert game["guerrera"].vida == 100 and "terminado" in game["mensaje"]


def test_step3_the_same_call_gives_three_damages(frames):
    game = run_step(frames, "paso3_herencia.py", ["space"] * 6)
    guerrera_rival = game["bandos"][1][0]
    assert guerrera_rival.vida == 100 - 7 - 22 - 5  # Guerrera, Mago y Arquera de Luz
    assert "(Arquera)" in game["mensaje"] or "(Guerrera)" in game["mensaje"]


def test_step4_choose_aim_attack_defend_and_no_repeat(frames):
    game = run_step(frames, "paso4_combate.py", ["2", "right", "a", "d", "2"])
    combate = game["combate"]
    assert combate.equipos[1].personajes[1].vida == 70 - 22  # el Mago de Luz ataca al Mago rival
    assert combate.equipos[1].personajes[0].defendiendo  # la Guerrera de Sombra se defiende
    assert "no puede actuar" in game["mensaje"]  # el Mago de Luz actuó el turno anterior


def test_step5_abstract_class_and_storm(frames):
    game = run_step(frames, "paso5_habilidades.py", ["2", "h"])
    with pytest.raises(TypeError):
        game["Personaje"]("Nadie", 50, 10, 10)
    rival = game["combate"].equipos[1].personajes
    assert [p.vida for p in rival] == [89, 59, 69] and game["combate"].equipos[0].personajes[1].recarga == 2


def test_step6_a_person_plays_and_then_the_machine(frames):
    game = run_step(frames, "paso6_jugadores.py", ["down", "return", "return", "return"])
    assert game["combate"].equipos[1].personajes[0].vida == 78  # el Mago de Luz atacó a la Guerrera
    assert isinstance(game["jugador"](), game["Maquina"])
    for _ in range(60):
        game["update"](1 / 60)
    assert game["combate"].activo is game["combate"].equipos[0]  # la máquina ya jugó


def test_tutorial_code_matches_the_real_programs():
    """Cada línea de código del tutorial existe en un paso o en el juego final."""
    sources = [*STEPS.glob("paso*.py"), *(ROOT / "games" / "guardianes").glob("*.py")]
    known = {line.rstrip() for path in sources for line in path.read_text(encoding="utf-8").splitlines()}
    blocks = re.findall(r"```python\n(.*?)```", TUTORIAL.read_text(encoding="utf-8"), re.S)
    assert len(blocks) > 20
    assert [line for block in blocks for line in block.splitlines()
            if line.strip() and line.rstrip() not in known and line.strip() != "```"] == []


def test_tutorial_links_point_to_existing_files():
    for target in re.findall(r"\]\(([^)#]+)\)", TUTORIAL.read_text(encoding="utf-8")):
        if not target.startswith("http"):
            assert (TUTORIAL.parent / target).resolve().exists(), target
