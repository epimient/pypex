# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""``pypex export --web`` y lo que el motor necesita en el navegador (desde 0.13, D-078).

La construcción real con pygbag y su prueba en Chrome no corren aquí: necesitan red y un
navegador. Están en la bitácora.
"""

import ast
import sys
from pathlib import Path

import pytest

import pypex as px
from pypex import _export as export
from pypex import core, gamepad
from pypex.cli import main

ROOT = Path(__file__).resolve().parents[1]


def write(path: Path, text: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def test_the_web_folder_has_the_code_the_engine_and_the_import_for_pygbag(tmp_path):
    game, app, out = tmp_path / "juego", tmp_path / "app", tmp_path / "juego" / "exportado"
    for name in ["main.py", "niveles.py", "assets/nave.png", ".git/config", "__pycache__/x.pyc",
                 "exportado/viejo-web/index.html", "entorno/pyvenv.cfg", "entorno/lib/x.py"]:
        write(game / name, 'import pypex as px\npx.run("Mi juego")\n' if name == "main.py" else "x")
    app.mkdir()
    export.prepare_web(game, app, out)
    files = sorted(p.relative_to(app).as_posix() for p in app.rglob("*") if p.is_file() and "pypex" not in p.parts)
    assert files == ["assets/nave.png", "main.py", "niveles.py"]
    lines = (app / "main.py").read_text(encoding="utf-8").splitlines()
    assert lines[0].startswith("import pygame") and lines[1:] == ["import pypex as px", 'px.run("Mi juego")']
    engine = {p.name for p in (app / "pypex").iterdir()}
    assert {"core.py", "graphics.py", "fonts"} <= engine
    assert not engine & {"cli.py", "_doctor.py", "_licencias", "plantilla", "__pycache__"}
    # pygbag tomaría por un paquete de PyPI cualquier módulo del motor que se importe y falte.
    imported = set()
    for path in (app / "pypex").glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom) and node.level == 1:
                imported |= {node.module} if node.module else {alias.name for alias in node.names}
    assert {f"{name}.py" for name in imported} <= engine, imported


def test_without_pygbag_it_says_how_to_install_it(tmp_path, monkeypatch):
    monkeypatch.setattr(export.importlib.util, "find_spec", lambda name: None)
    with pytest.raises(export.ExportError, match=r'pip install "pypex-engine\[web\]"'):
        export.export_web(tmp_path)


@pytest.mark.parametrize("game", ["examples/fisica", "games/demolition", "games/motocross"])
def test_games_with_physics_are_not_exported_for_the_browser(game, monkeypatch):
    monkeypatch.setattr(export.importlib.util, "find_spec", lambda name: object())
    with pytest.raises(export.ExportError, match="física"):
        export.export_web(ROOT / game)


def test_the_web_notices(tmp_path):
    export._write_web_notices(tmp_path, "1.2.3")
    notice = (tmp_path / "AVISOS.txt").read_text(encoding="utf-8")
    assert "PyPex 1.2.3" in notice and "tree/v1.2.3" in notice and f"cdn/{export.PYGBAG}/" in notice
    assert sorted(p.name for p in (tmp_path / "LICENCIAS").iterdir()) == [
        "noto-sans-OFL-1.1.txt", "pygbag-MIT.txt", "pypex-MPL-2.0.txt"]


def test_the_command(tmp_path, monkeypatch, capsys):
    write(tmp_path / "main.py", 'import pypex as px\n\ndef draw():\n    pass\n\npx.run("Hola", 80, 60)\n')
    calls = []
    monkeypatch.setattr(export, "export_web", lambda *args: calls.append(args) or tmp_path / "exportado" / "Hola-web")
    assert main(["export", "--web", str(tmp_path)]) == 0
    assert calls == [(tmp_path, None, None)] and "Hola-web.zip" in capsys.readouterr().out


def test_in_the_browser_the_loop_hands_over_each_frame(frames, monkeypatch):
    """Lo que hace pygbag, imitado: la partida va en asyncio y cede en cada fotograma."""
    handed = []
    monkeypatch.setattr(sys, "platform", "emscripten")
    original = core.asyncio.sleep

    async def sleep(seconds):
        handed.append(seconds)
        await original(0)

    monkeypatch.setattr(core.asyncio, "sleep", sleep)
    seen = []
    frames([[]] * 3)
    px.run(game={"load": lambda: seen.append("load"), "draw": lambda: seen.append("draw")})
    assert seen == ["load"] + ["draw"] * 4 and handed == [0] * 4 and not core._running


def test_without_gamepad_support_there_is_simply_no_gamepad(monkeypatch):
    monkeypatch.setitem(sys.modules, "pygame._sdl2.controller", None)  # como el pygame-ce del navegador
    gamepad._open()
    assert gamepad.get_count() == 0 and gamepad.is_down("a") is False and gamepad.get_axis("leftx") == 0.0
    monkeypatch.setattr(gamepad, "_SUPPORTED", False)
    gamepad._open()
    assert gamepad.get_count() == 0
