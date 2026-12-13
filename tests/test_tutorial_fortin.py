# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Cada paso del tutorial de Fortín se ejecuta y hace lo que el texto promete."""

import ast
import re
import runpy
import shutil
from pathlib import Path

import pygame
import pytest

STEPS = Path(__file__).resolve().parents[1] / "examples" / "tutorial_fortin"
ROOT = STEPS.parents[1]


def run_step(frames, name, events, dt=1 / 60):
    """Ejecuta un paso como lo haría ``python pasoN.py``; devuelve sus globales reales."""
    frames(events, dt=dt)
    game = runpy.run_path(str(STEPS / name), run_name="__main__")
    return game["load"].__globals__  # run_path devuelve una copia; esta es la real


def click(col, row, button=1):
    pos = (col * 32 + 16, row * 32 + 16)
    return [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=button),
            pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=button)]


def press(name):
    return [pygame.event.Event(pygame.KEYDOWN, key=getattr(pygame, f"K_{name}"))]


def test_every_step_file_is_covered():
    assert sorted(p.name for p in STEPS.glob("paso*.py")) == [
        "paso1_mapa.py",
        "paso2_torres.py",
        "paso3_enemigos.py",
        "paso4_disparos.py",
        "paso5_efectos.py",
        "paso6_panel.py",
        "paso7_juego.py",
    ]


def test_step1_finds_the_route(frames):
    game = run_step(frames, "paso1_mapa.py", [[]])
    route = game["routes"][0]
    assert route[0] == (0, 5) and route[-1] == game["castle"] and len(route) == 28


def test_step2_places_sells_and_refuses_to_close_the_path(frames):
    game = run_step(frames, "paso2_torres.py", [click(3, 3), click(4, 3), click(4, 3, button=3), click(18, 5)])
    assert list(game["towers"]) == [(3, 3)]
    assert game["gold"] == 60 - 20 - 20 + 10
    assert game["message"] == "Bloquearía el camino."


def test_step3_enemies_walk_to_the_castle_and_go_around_towers(frames):
    game = run_step(frames, "paso3_enemigos.py", [[]] * 5 + [click(8, 9)] + [[]] * 1200, dt=1 / 30)
    assert game["lives"] < 10
    assert (8, 9) in game["towers"]
    for enemy in game["enemies"]:
        assert (8, 9) not in enemy["path"]


def test_step4_towers_shoot_and_earn_gold(frames):
    events = [click(2, 4), click(4, 4), press("2"), [], [], [], [], [], [], [], [], [], [], [], [], [], []]
    game = run_step(frames, "paso4_disparos.py", events + [[]] * 900, dt=1 / 30)
    assert game["chosen"] == "bombarda"
    assert game["gold"] > 60 - 40       # ha ganado oro derrotando enemigos
    assert game["lives"] > 0


def test_step5_effects_and_sounds(frames):
    game = run_step(frames, "paso5_efectos.py", [click(2, 4), []])
    assert game["effects"]["build"].count() == 10
    assert set(game["sounds"]) == {"place", "sell", "deny", "shoot", "boom", "castle", "wave"}


def test_step6_buttons_and_waves(frames):
    start = [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(530, 440), button=1),
             pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(530, 440), button=1)]
    game = run_step(frames, "paso6_panel.py", [click(2, 4), start] + [[]] * 1500, dt=1 / 30)
    assert game["wave"] == 2 and game["state"] == "build"
    assert game["gold"] > 40 + 10           # algún caracol derrotado y el premio de la oleada


def test_step6_can_be_won(frames):
    game = run_step(frames, "paso6_panel.py", [[]])
    live = game
    live["gold"] = 10_000
    for col, row in ((2, 4), (2, 6), (4, 4), (4, 6), (7, 9), (11, 9), (16, 4), (16, 6), (14, 9), (9, 1)):
        live["chosen"] = "bombarda" if (col + row) % 2 else "ballesta"
        live["place_tower"](col, row)
    for _ in range(5):
        live["start_wave"]()
        for _ in range(3000):
            live["update"](0.1)
            if live["state"] != "wave":
                break
    assert live["state"] == "won"


def test_tutorial_code_matches_the_real_programs():
    """Cada línea de código del tutorial existe en un paso o en el juego final."""
    tutorial = (ROOT / "docs" / "tutorial" / "fortin.md").read_text()
    sources = list(STEPS.glob("paso*.py"))
    known = {line.rstrip() for path in sources for line in path.read_text().splitlines()}
    blocks = re.findall(r"```python\n(.*?)```", tutorial, re.S)
    assert len(blocks) > 20
    missing = [
        line for block in blocks for line in block.splitlines()
        if line.strip() and line.rstrip() not in known
    ]
    assert missing == []


def test_tutorial_links_point_to_existing_files():
    tutorial = (ROOT / "docs" / "tutorial" / "fortin.md").read_text()
    base = ROOT / "docs" / "tutorial"
    for target in re.findall(r"\]\(([^)#]+)\)", tutorial):
        assert (base / target).resolve().exists(), target


# --- Seguir el tutorial solo con el texto -------------------------------------


def program_parts(text):
    """Imports, constantes y funciones de un programa, por nombre."""
    lines = text.splitlines()
    parts = {}
    for node in ast.parse(text).body:
        if isinstance(node, ast.FunctionDef):
            name = node.name
        elif isinstance(node, ast.Assign):
            name = ast.unparse(node.targets[0])
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            name = ast.unparse(node)
        else:
            continue
        parts[name] = "\n".join(lines[node.lineno - 1:node.end_lineno])
    return parts


def rebuild_from_the_text():
    """Escribe cada paso como lo haría un lector: el paso 1 entero y, en cada
    paso siguiente, sustituye o añade lo que muestran sus bloques de código."""
    tutorial = (ROOT / "docs" / "tutorial" / "fortin.md").read_text()
    sections = re.split(r"\n## Paso (\d) ", tutorial)[1:]
    programs, parts = {}, {}
    for number, section in zip(sections[::2], sections[1::2]):
        for block in re.findall(r"```python\n(.*?)```", section, re.S):
            try:
                found = program_parts(block)
            except SyntaxError:
                continue  # trozo de una función ya mostrada entera en otro bloque
            parts.update(found)
        programs[int(number)] = parts.copy()
    return programs


def as_program(parts, title):
    imports = [code for name, code in parts.items() if name.startswith(("import ", "from "))]
    others = [code for name, code in parts.items() if not name.startswith(("import ", "from "))]
    return "\n".join(imports) + "\n\n" + "\n\n\n".join(others) + f'\n\n\npx.run("{title}", WIDTH, HEIGHT)\n'


def test_the_text_alone_rebuilds_every_step():
    """Lo que dice el texto basta para escribir cada programa del tutorial."""
    rebuilt = rebuild_from_the_text()
    finals = {n: STEPS / name for n, name in enumerate(
        ["paso1_mapa.py", "paso2_torres.py", "paso3_enemigos.py", "paso4_disparos.py",
         "paso5_efectos.py", "paso6_panel.py"], start=1)}
    finals[7] = STEPS / "paso7_juego.py"
    for number, path in finals.items():
        real = program_parts(path.read_text())
        mine = rebuilt[number]
        assert {k: mine.get(k) for k in real} == real, f"paso {number}"


def test_the_rebuilt_steps_run(frames, tmp_path):
    """Los programas escritos solo con el texto arrancan en una carpeta limpia."""
    for folder in ("assets", "sounds", "maps"):
        shutil.copytree(STEPS / folder, tmp_path / folder)
    rebuilt = rebuild_from_the_text()
    for number in range(1, 7):
        path = tmp_path / f"paso{number}.py"
        path.write_text(as_program(rebuilt[number], f"Paso {number}"))
        frames([click(3, 3), click(530 // 32, 440 // 32)] + [[]] * 60, dt=1 / 30)
        runpy.run_path(str(path), run_name="__main__")
