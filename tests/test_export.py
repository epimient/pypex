# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""``pypex export`` (P10-06, P10-07, D-054).

Las pruebas rápidas siempre se ejecutan. La exportación real tarda y necesita
PyInstaller: solo corre con ``PYPEX_PRUEBA_EXPORT=1`` (lo hace la integración
continua en Linux y en Windows).
"""

import os
import shutil
import subprocess
import sys
import time
from importlib import resources
from pathlib import Path

import pytest

from pypex import _export as export
from pypex.cli import main

ROOT = Path(__file__).resolve().parents[1]


def write(path: Path, text: str = "") -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


@pytest.mark.parametrize("source, expected", [
    ('import pypex as px\npx.run("Mi juego", 640, 480)', "Mi juego"),
    ('import pypex\npypex.run(title="Otro")', "Otro"),
    ('import pypex as motor\nimport subprocess\nsubprocess.run("ls")\nmotor.run("Bien")', "Bien"),
    ('import pypex as px\nTITULO = "x"\npx.run(TITULO)', None),
    ('import pypex as px\npx.run()', None),
])
def test_the_name_comes_from_a_fixed_title_in_px_run(tmp_path, source, expected):
    assert export.game_name(write(tmp_path / "main.py", source)) == expected


def test_names_are_valid_files_on_windows():
    assert export.safe_name('¿Qué: "juego"?') == "¿Qué juego"
    assert export.safe_name(" ... ") == "juego"
    assert [export.safe_name(n) for n in ("CON", "aux.txt", "Consola", "COM10", "Dos\nlíneas")] == [
        "_CON", "_aux.txt", "Consola", "COM10", "Doslíneas"]


@pytest.mark.parametrize("path, component", [
    ("pygame/display.cpython-312-x86_64-linux-gnu.so", "pygame"),
    ("pygame/_sdl2/video.cpython-312-x86_64-linux-gnu.so", "pygame"),
    ("python3.12/lib-dynload/_json.cpython-312-x86_64-linux-gnu.so", "python"),
    ("_ctypes.pyd", "python"),
    ("libpython3.12.so.1.0", "python"),
    ("pygame_ce.libs/libSDL2_image-2-d6906c81.0.so.0.800.12", "sdl2_image"),
    ("pygame_ce.libs/libSDL2-2-50d19f93.0.so.0.3200.10", "sdl2"),
    ("SDL2_ttf.dll", "sdl2_ttf"),
    ("pygame_ce.libs/libopusfile-96d7a9c0.so.0.4.5", "opusfile"),
    ("pygame_ce.libs/libsharpyuv-f86ac02c.so.0.1.2", "webp"),
    ("libz.so.1", "zlib"),
    ("libstdc++.so.6", "gcc"),
    ("select.pyd", "python"),
    ("libzstd.so.1", "zstd"),
    ("VCRUNTIME140_1.dll", "msvc"),
    ("api-ms-win-core-file-l1-2-0.dll", "msvc"),
    ("ucrtbase.dll", "msvc"),
    ("numpy/_core/_multiarray_umath.cpython-312-x86_64-linux-gnu.so", None),
    ("libdesconocida.so.1", None),
    ("libuuid.so.1", "libuuid"),
    ("libffi.so.8", "libffi"),
    ("libffi-8.dll", "libffi"),
    ("libsqlite3.so.0", "sqlite"),
    ("sqlite3.dll", "sqlite"),
    ("libmpdec.so.4", "mpdecimal"),
    ("libreadline.so.8", None),
    ("pymunk/_chipmunk.abi3.so", "pymunk"),
    ("_cffi_backend.cpython-312-x86_64-linux-gnu.so", "cffi"),
    ("_cffi_backend.cp312-win_amd64.pyd", "cffi"),
])
def test_every_library_belongs_to_a_component_or_none(path, component):
    assert export.component_of(Path(path)) == component


def test_every_component_has_its_license_texts_in_the_package():
    texts = resources.files("pypex") / "_licencias"
    for title, spdx, files, source in export.COMPONENTS.values():
        assert files and all((texts / file).is_file() for file in files), title
    assert set(export.LIBRARIES.values()) <= set(export.COMPONENTS)


def test_an_unknown_library_stops_the_export(tmp_path):
    write(tmp_path / "pygame_ce.libs" / "libSDL2-2-abc.so.0")
    assert export._check_libraries(tmp_path) == {"sdl2"}
    write(tmp_path / "numpy" / "_core.cpython-312-x86_64-linux-gnu.so")
    with pytest.raises(export.ExportError, match="sin su aviso de licencia(.|\n)*_core"):
        export._check_libraries(tmp_path)


def test_only_a_previous_export_is_replaced(tmp_path):
    target = tmp_path / "Mio-linux"
    export._check_replaceable(target)  # no existe: se puede crear
    write(target / "tesis.txt")
    with pytest.raises(export.ExportError, match="no es una exportación"):
        export._check_replaceable(target)
    write(target / "AVISOS.txt")
    (target / "_internal").mkdir()
    export._check_replaceable(target)  # la exportación anterior sí se sustituye
    archive = tmp_path / "Mio-linux.zip"
    archive.write_bytes(b"no es un zip")
    with pytest.raises(export.ExportError, match="Mio-linux.zip"):
        export._check_replaceable(target)
    shutil.make_archive(str(target), "zip", tmp_path, target.name)
    export._check_replaceable(target)
    assert (target / "tesis.txt").is_file()


def test_game_files_skip_code_hidden_folders_venvs_and_old_exports(tmp_path):
    for name in ["main.py", "nivel.py", "assets/nave.png", "maps/1.txt", "LICENSE",
                 ".git/config", "__pycache__/main.cpython-312.pyc", "exportado/Juego-linux/x",
                 "entorno/pyvenv.cfg", "entorno/lib/algo.png", "fuera/x.png"]:
        write(tmp_path / name)
    files = export.game_files(tmp_path, (tmp_path / "fuera").resolve())
    assert sorted(path.as_posix() for path in files) == ["LICENSE", "assets/nave.png", "maps/1.txt"]


def test_notices_list_the_components_and_where_pypex_code_is(tmp_path):
    export._write_notices(tmp_path, {"pypex", "pygame", "sdl2"}, "1.2.3")
    notice = (tmp_path / "AVISOS.txt").read_text(encoding="utf-8")
    assert "PyPex 1.2.3: MPL-2.0" in notice
    assert "https://github.com/epimient/pypex/tree/v1.2.3" in notice
    assert "pygame-ce: LGPL-2.1" in notice and "_internal/" in notice
    assert sorted(path.name for path in (tmp_path / "LICENCIAS").iterdir()) == [
        "pygame-ce-LGPL-2.1.txt", "pypex-MPL-2.0.txt", "sdl2.txt", "sdl_gfx.txt"]


def test_without_pyinstaller_it_says_how_to_install_it(tmp_path, monkeypatch):
    monkeypatch.setattr(export.importlib.util, "find_spec", lambda name: None)
    with pytest.raises(export.ExportError, match=r'pip install "pypex-engine\[export\]"'):
        export.export(tmp_path)


def test_the_command_stops_on_project_errors(tmp_path, capsys):
    assert main(["export", str(tmp_path)]) == 1
    output = capsys.readouterr()
    assert "No existe" in output.out and "corrige los errores" in output.err


@pytest.mark.skipif(os.environ.get("PYPEX_PRUEBA_EXPORT") != "1",
                    reason="exportación real: PYPEX_PRUEBA_EXPORT=1 (lenta, necesita PyInstaller)")
@pytest.mark.parametrize("game, name", [("games/invaders", "Invasores de PyPex"),
                                        ("examples/escenas", "Escenas"),
                                        ("examples/fisica", "Física"),
                                        ("biblioteca estándar", "Sonda")])
def test_exported_game_starts_without_python_and_carries_its_licenses(tmp_path, game, name):
    if game == "examples/fisica":
        pytest.importorskip("pymunk", reason='necesita pip install "pypex-engine[physics]"')
    source = ROOT / game
    if game == "biblioteca estándar":  # módulos que en Linux traen bibliotecas del sistema
        source = tmp_path / "sonda"
        write(source / "main.py",
              "import asyncio, bz2, ctypes, decimal, lzma, pdb, sqlite3, ssl, uuid\n"
              "import pypex as px\n\ndef load():\n    uuid.uuid1()\n"
              "    sqlite3.connect(':memory:').execute('select 1')\n"
              "    ctypes.sizeof(ctypes.c_int)\n\npx.run('Sonda', 320, 180)\n")
    assert main(["export", str(source), "--output", str(tmp_path)]) == 0
    folder = tmp_path / f"{name}-{export.platform_name()}"
    executable = folder / (name + (".exe" if sys.platform == "win32" else ""))
    assert (folder / "AVISOS.txt").is_file() and (folder.with_suffix(".zip")).is_file()
    assert {"pypex-MPL-2.0.txt", "python.txt", "pygame-ce-LGPL-2.1.txt", "sdl2.txt"} <= {
        path.name for path in (folder / "LICENCIAS").iterdir()}
    assert not list((folder / "_internal").rglob("*readline*"))  # GPL
    # Sin las variables de este Python: el juego no debe necesitarlo.
    env = {key: os.environ[key] for key in ("SYSTEMROOT", "TEMP", "TMP") if key in os.environ}
    env.update(SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    game_process = subprocess.Popen([str(executable)], env=env, cwd=tmp_path,
                                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    time.sleep(3)
    alive = game_process.poll() is None
    game_process.kill()
    output = game_process.communicate()[0]
    assert alive, f"El juego exportado se cerró solo:\n{output}"
