# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Comando pypex: new, run, doctor y version (P04-03 a P04-09, D-036)."""

import os
import runpy
import subprocess
import sys
import time
from pathlib import Path

import pygame
import pytest

from pypex import cli, core

from .conftest import key

ROOT = Path(__file__).resolve().parents[1]
GAMES = ["invaders", "platformer", "defense"]


def pypex(*args):
    """``python -m pypex …`` en otro proceso, sin pantalla ni sonido."""
    env = {**os.environ, "SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"}
    return subprocess.run(
        [sys.executable, "-m", "pypex", *map(str, args)],
        capture_output=True, text=True, timeout=120, env=env,
    )


def write_game(folder, code):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "main.py").write_text(code, encoding="utf-8")
    return folder


def run(*args):
    return cli.main(["run", *map(str, args)])


@pytest.fixture(autouse=True)
def clean_options():
    yield
    core._options = core._Options()


# --- version y ayuda ---------------------------------------------------------


def test_version_lists_every_piece(capsys):
    assert cli.main(["version"]) == 0
    out = capsys.readouterr().out
    for piece in ("PyPex", "pygame-ce", "SDL", "Python"):
        assert piece in out


def test_python_dash_m_pypex_is_the_same_command():
    result = pypex("version")
    assert result.returncode == 0
    assert result.stdout.startswith("PyPex ")
    assert "pygame-ce 2." in result.stdout
    assert result.stderr == ""  # sin el saludo de pygame


def test_help_and_usage_errors_are_in_spanish(capsys):
    assert cli.main([]) == 0
    out = capsys.readouterr().out
    assert out.startswith("uso: pypex")
    assert "órdenes" in out and "muestra esta ayuda" in out
    with pytest.raises(SystemExit) as caught:
        cli.main(["corre"])
    assert caught.value.code == 2
    assert "orden desconocida: 'corre'" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        cli.main(["run", "--frames", "cero"])
    assert "debe ser un entero positivo" in capsys.readouterr().err


# --- new ---------------------------------------------------------------------


def test_new_creates_a_project_that_runs_both_ways(tmp_path, frames, capsys):
    folder = tmp_path / "mi juego"
    assert cli.main(["new", str(folder)]) == 0
    assert sorted(p.relative_to(folder).as_posix() for p in folder.rglob("*")) == [
        "AGENTS.md", "README.md", "assets", "assets/player.png", "main.py",
    ]
    assert 'pypex run "' in capsys.readouterr().out  # comillas: la ruta tiene espacios
    image = pygame.image.load(str(folder / "assets" / "player.png"))
    assert image.get_size() == (32, 32)

    assert run(folder, "--headless", "--frames", "10") == 0  # pypex run

    frames([[key("right")], *[[]] * 10, [key("escape")], []], dt=0.1)  # python main.py
    game = runpy.run_path(str(folder / "main.py"), run_name="__main__")
    assert game["x"] > (640 - 32) / 2


def test_new_never_overwrites(tmp_path, capsys):
    folder = tmp_path / "juego"
    folder.mkdir()
    (folder / "main.py").write_text("# mío\n")
    assert cli.main(["new", str(folder)]) == 1
    assert "ya existe y no está vacía" in capsys.readouterr().err
    assert (folder / "main.py").read_text() == "# mío\n"
    assert sorted(p.name for p in folder.iterdir()) == ["main.py"]
    empty = tmp_path / "vacia"
    empty.mkdir()
    assert cli.main(["new", str(empty)]) == 0


# --- run ---------------------------------------------------------------------


def test_run_explains_a_missing_folder_or_main(tmp_path, capsys):
    assert run(tmp_path / "no_existe") == 1
    assert "no existe" in capsys.readouterr().err
    assert run(tmp_path) == 1
    assert "no hay main.py" in capsys.readouterr().err


def test_run_says_what_to_add_when_px_run_is_missing(tmp_path, capsys):
    write_game(tmp_path, "import pypex as px\ndef draw():\n    pass\n")
    assert run(tmp_path) == 1
    err = capsys.readouterr().err
    assert "terminó sin llamar a px.run()" in err
    assert 'px.run("Mi juego", 640, 480)' in err


def test_run_accepts_a_file_and_the_game_imports_its_own_modules(tmp_path):
    (tmp_path / "ayuda.py").write_text("VALOR = 3\n")
    code = "import pypex as px\nimport ayuda\nassert ayuda.VALOR == 3\npx.run()\n"
    (tmp_path / "juego.py").write_text(code)
    assert run(tmp_path / "juego.py", "--headless", "--frames", "1") == 0
    assert "ayuda" not in sys.modules or sys.modules.pop("ayuda")


def test_run_shows_the_error_without_launcher_lines(tmp_path, capsys):
    write_game(
        tmp_path,
        "import pypex as px\ndef load():\n    px.graphics.new_sprite('assets/nave.png')\npx.run()\n",
    )
    assert run(tmp_path, "--headless", "--frames", "3") == 1
    err = capsys.readouterr().err
    assert err.startswith("Traceback")
    assert "runpy" not in err and "cli.py" not in err
    assert "FileNotFoundError: No se encontró la imagen 'assets/nave.png'" in err
    if sys.version_info >= (3, 11):
        assert "En tu juego: " in err and "línea 3, en load()" in err


@pytest.mark.parametrize("name", GAMES)
def test_the_three_games_start_headless_and_save_a_screenshot(tmp_path, name):
    shot = tmp_path / f"{name}.png"
    assert run(ROOT / "games" / name, "--headless", "--frames", "120", "--screenshot", shot) == 0
    assert pygame.image.load(str(shot)).get_size() == (640, 480)


COUNTER = """
import random
import pypex as px

updates = []

def update(dt):
    updates.append(dt)

def draw():
    for _ in range(40):
        px.graphics.set_color(random.random(), random.random(), random.random())
        px.graphics.rectangle("fill", random.randrange(100), random.randrange(80), 8, 8)

def keypressed(key):
    pass

px.run("Azar", 100, 80)
print("fotogramas", len(updates), "dt", set(updates))
"""


def test_frames_headless_and_seed_make_runs_repeatable(tmp_path, capsys):
    write_game(tmp_path, COUNTER)
    shots = []
    for seed in (7, 7, 8):
        shots.append(tmp_path / f"captura{len(shots)}.png")
        assert run(tmp_path, "--headless", "--frames", 25, "--seed", seed, "--screenshot", shots[-1]) == 0
    out = capsys.readouterr().out
    assert out.count(f"fotogramas 25 dt {{{1 / 60}}}") == 3  # 25 fotogramas, dt fijo
    first, same, other = (shot.read_bytes() for shot in shots)
    assert first == same
    assert first != other


PRESSES = """
import pypex as px

frame = 0

def update(dt):
    global frame
    frame += 1
    if px.keyboard.is_down("right"):
        print(frame, "derecha sostenida")

def keypressed(key):
    print(frame + 1, "pulsa", key)

def keyreleased(key):
    print(frame + 1, "suelta", key)

px.run("Teclas", 100, 80)
"""


def test_press_simulates_keys_on_the_given_frames(tmp_path, capsys):
    write_game(tmp_path, PRESSES)
    assert run(tmp_path, "--headless", "--frames", 6, "--press", "right@2+3", "--press", "space@4") == 0
    assert capsys.readouterr().out.splitlines() == [
        "2 pulsa right", "2 derecha sostenida", "3 derecha sostenida", "4 pulsa space",
        "4 derecha sostenida", "5 suelta right", "5 suelta space",
    ]


@pytest.mark.parametrize("bad", ["right", "right@0", "right@2+0", "right@x", "nada@3"])
def test_press_rejects_a_bad_key_or_frame(tmp_path, capsys, bad):
    write_game(tmp_path, PRESSES)
    with pytest.raises(SystemExit) as stop:
        run(tmp_path, "--headless", "--press", bad)
    assert stop.value.code == 2
    assert "--press" in capsys.readouterr().err


CAMERA = """
import pypex as px

def draw():
    px.graphics.translate(-300, -300)  # la cámara no debe mover la caja
    px.graphics.set_color(0, 0.5, 0)
    px.graphics.rectangle("fill", 300, 300, 400, 400)

px.run("Cámara", 400, 300)
"""


def test_stats_box_sits_on_top_without_touching_the_game(tmp_path):
    write_game(tmp_path, CAMERA)
    plain, stats = tmp_path / "sin.png", tmp_path / "con.png"
    assert run(tmp_path, "--headless", "--frames", 3, "--screenshot", plain) == 0
    assert run(tmp_path, "--headless", "--frames", 3, "--screenshot", stats, "--stats") == 0
    plain, stats = pygame.image.load(str(plain)), pygame.image.load(str(stats))
    assert plain.get_at((8, 8)) == (0, 128, 0, 255)
    assert stats.get_at((8, 8)) != plain.get_at((8, 8))  # la caja, arriba a la izquierda
    for point in ((200, 150), (390, 290), (300, 40)):
        assert stats.get_at(point) == plain.get_at(point)


def test_profile_lists_only_functions_of_the_game(tmp_path, capsys):
    code = (
        "import pypex as px\n"
        "def heavy():\n    return sum(range(20000))\n"
        "def update(dt):\n    heavy()\n"
        "px.run()\n"
    )
    write_game(tmp_path, code)
    assert run(tmp_path, "--headless", "--frames", 20, "--profile") == 0
    out = capsys.readouterr().out
    assert "Funciones de tu juego que más tiempo usaron" in out
    rows = out.split("función\n", 1)[1].strip().splitlines()
    assert [row.split()[-1] for row in rows] == ["update", "heavy"]
    assert all(row.split()[0] == "20" for row in rows)
    assert "pypex" not in out.split("función\n", 1)[1]


# --- doctor ------------------------------------------------------------------


@pytest.mark.parametrize("name", GAMES)
def test_doctor_passes_the_three_games_without_project_warnings(capsys, name):
    assert cli.main(["doctor", str(ROOT / "games" / name)]) == 0
    project = capsys.readouterr().out.split("\nProyecto ", 1)[1]
    assert "[aviso]" not in project and "[error]" not in project
    assert "Arranca y dibuja 60 fotogramas" in project


def test_doctor_without_folder_checks_only_the_environment(capsys):
    assert cli.main(["doctor"]) == 0
    out = capsys.readouterr().out
    assert "\nEntorno\n" in out and "\nProyecto " not in out
    assert "[ok] Python" in out and "[ok] pygame-ce" in out


def test_doctor_reports_each_problem_with_place_and_fix(tmp_path, capsys):
    (tmp_path / "assets").mkdir()
    pygame.image.save(pygame.Surface((4, 4)), str(tmp_path / "assets" / "grass.png"))
    (tmp_path / "maps").mkdir()
    (tmp_path / "maps" / "1.txt").write_text("...\n..\n")
    code = (
        "import pypex as px\n"
        "def load():\n"
        "    px.graphics.new_sprite('assets/gras.png')\n"
        "    px.tilemap.load(f'maps/{1}.txt')\n"
        "    px.audio.new_source(f'sounds/{1}.wav')\n"
        "def updte(dt):\n    pass\n"
        "def draw(dt):\n    pass\n"
    )
    write_game(tmp_path, code)
    assert cli.main(["doctor", str(tmp_path)]) == 1
    out = capsys.readouterr().out
    assert "no llama a px.run()" in out
    assert "línea 3: no existe la imagen 'assets/gras.png'" in out
    assert "¿Quisiste decir 'assets/grass.png'?" in out
    assert "maps/1.txt: Todas las filas del mapa" in out
    assert "línea 5: no existe el sonido f'sounds/{1}.wav'" in out
    assert "línea 6: la función updte se parece a update" in out
    assert "línea 8: draw debe definirse sin parámetros" in out
    assert "[omitido] Prueba de arranque" in out


def test_doctor_catches_errors_that_only_show_when_running(tmp_path, capsys):
    write_game(tmp_path, "import pypex as px\ndef update(dt):\n    1 / 0\npx.run()\n")
    assert cli.main(["doctor", str(tmp_path)]) == 1
    out = capsys.readouterr().out
    assert "El juego falla al arrancar sin pantalla" in out
    assert "ZeroDivisionError" in out


def test_doctor_does_not_say_that_a_game_object_does_nothing(tmp_path, capsys):
    write_game(tmp_path, (
        "import pypex as px\n"
        "class Partida:\n"
        "    def update(self, dt):\n"
        "        pass\n"
        "px.run(game=Partida())\n"
    ))
    assert cli.main(["doctor", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "no hará nada" not in out
    assert "Funciones de PyPex: las del objeto indicado en game=." in out


def test_doctor_on_a_syntax_error(tmp_path, capsys):
    write_game(tmp_path, "def load(:\n")
    assert cli.main(["doctor", str(tmp_path)]) == 1
    assert "línea 1: error de sintaxis" in capsys.readouterr().out


# --- --watch -----------------------------------------------------------------


def read_until(process, text, seconds=15):
    """Líneas de salida hasta encontrar ``text`` (o falla al pasar ``seconds``)."""
    seen = []
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        line = process.stdout.readline()
        if not line:
            break
        seen.append(line.rstrip("\n"))
        if text in line:
            return seen
    raise AssertionError(f"No apareció {text!r}; salida: {seen}")


def touch(path):
    later = time.time() + 5
    os.utime(path, (later, later))


def test_watch_restarts_once_per_save_and_survives_errors(tmp_path):
    game = write_game(
        tmp_path / "juego",
        "import pypex as px\ndef load():\n    print('arranque', flush=True)\npx.run()\n",
    )
    env = {**os.environ, "PYTHONUNBUFFERED": "1"}
    process = subprocess.Popen(
        [sys.executable, "-m", "pypex", "run", str(game), "--watch", "--headless", "--frames", "5"],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env,
    )
    try:
        read_until(process, "terminó sin errores")
        touch(game / "main.py")
        seen = read_until(process, "terminó sin errores")
        assert seen.count("arranque") == 1
        assert "PyPex: cambió main.py; reiniciando." in seen

        (game / "main.py").write_text("x = (\n")
        touch(game / "main.py")
        seen = read_until(process, "terminó con un error")
        assert any("SyntaxError" in line for line in seen)

        (game / "main.py").write_text("import pypex as px\nprint('arreglado', flush=True)\npx.run()\n")
        touch(game / "main.py")
        assert "arreglado" in read_until(process, "terminó sin errores")
        assert process.poll() is None  # sigue vigilando
    finally:
        process.terminate()
        process.wait(timeout=10)
