# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""``pypex doctor`` (desde 0.4, D-036): revisa el entorno y un proyecto.

Cada problema dice qué pasa, dónde y cómo arreglarlo. Devuelve 0 si no hay
errores (los avisos no cuentan) y 1 si los hay, para integración continua.
"""

from __future__ import annotations

import ast
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from . import _hints

START_FRAMES = 60
START_TIMEOUT = 60  # segundos
LOADERS = {"new_sprite": "la imagen", "new_font": "la fuente", "new_source": "el sonido"}
MAP = "el mapa"


class Report:
    def __init__(self) -> None:
        self.errors = 0
        self.warnings = 0
        self.notices: set[str] = set()  # avisos ya dados, para no repetirlos al arrancar

    def section(self, title: str) -> None:
        print(f"\n{title}")

    def line(self, level: str, text: str) -> None:
        if level == "error":
            self.errors += 1
        elif level == "aviso":
            self.warnings += 1
        first, *rest = text.split("\n")
        print(f"  [{level}] {first}")
        for extra in rest:
            print(f"      {extra}")


def doctor(target: Path | None) -> int:
    print("PyPex doctor")
    report = Report()
    _environment(report)
    if target is not None:
        _project(report, target)
    print()
    if report.errors:
        print(f"Resultado: {_count(report.errors, 'error', 'errores')} y "
              f"{_count(report.warnings, 'aviso', 'avisos')}.")
        return 1
    if report.warnings:
        print(f"Resultado: sin errores; {_count(report.warnings, 'aviso', 'avisos')}.")
    else:
        print("Resultado: todo bien.")
    return 0


def _count(number: int, one: str, many: str) -> str:
    return f"{number} {one if number == 1 else many}"


# --- Entorno -----------------------------------------------------------------


def _environment(report: Report) -> None:
    import pygame

    import pypex

    report.section("Entorno")
    python = sys.version.split()[0]
    if sys.version_info >= (3, 10):
        report.line("ok", f"Python {python} ({sys.executable})")
    else:
        report.line("error", f"Python {python}: PyPex necesita Python 3.10 o posterior.")
    report.line("ok", f"PyPex {pypex.__version__} ({Path(pypex.__file__).parent})")

    version = tuple(int(part) for part in re.findall(r"\d+", pygame.version.ver)[:3])
    sdl = ".".join(str(part) for part in pygame.get_sdl_version())
    if not getattr(pygame, "IS_CE", False):
        report.line(
            "error",
            f"Está instalado pygame {pygame.version.ver}, no pygame-ce. PyPex necesita "
            "pygame-ce:\npip uninstall pygame && pip install pygame-ce",
        )
    elif (2, 5, 8) <= version < (2, 6):
        report.line("ok", f"pygame-ce {pygame.version.ver} (SDL {sdl})")
    else:
        report.line(
            "aviso",
            f"pygame-ce {pygame.version.ver}: PyPex está probado con la serie 2.5 "
            "(2.5.8 o posterior).",
        )

    if sys.prefix != sys.base_prefix:
        report.line("ok", f"Entorno virtual activo: {sys.prefix}")
    else:
        report.line(
            "aviso",
            "No hay un entorno virtual activo. Funciona si PyPex está instalado para este "
            "Python, pero se recomienda uno por proyecto:\npython -m venv .venv",
        )

    if shutil.which("pypex"):
        report.line("ok", "El comando pypex está en el PATH.")
    else:
        report.line(
            "aviso",
            "El comando pypex no está en el PATH: usa python -m pypex en su lugar, "
            "o activa el entorno virtual donde instalaste PyPex.",
        )

    try:
        pygame.display.init()
        driver = pygame.display.get_driver()
        if driver in ("dummy", "offscreen"):
            report.line(
                "aviso",
                f"Sin pantalla (controlador {driver}): solo funcionará pypex run --headless.",
            )
        else:
            report.line("ok", f"Vídeo disponible ({driver}).")
    except pygame.error as error:
        report.line(
            "aviso",
            f"Sin vídeo ({error}): solo funcionará pypex run --headless.",
        )
    try:
        pygame.mixer.init()
        report.line("ok", "Sonido disponible.")
    except pygame.error as error:
        report.line("aviso", f"Sin sonido ({error}): los juegos seguirán, pero en silencio.")
    pygame.quit()


# --- Proyecto ----------------------------------------------------------------


def _project(report: Report, target: Path) -> None:
    main = target / "main.py" if target.is_dir() else target
    report.section(f"Proyecto {_hints.show(target)}")
    if not main.is_file():
        report.line(
            "error",
            f"No existe {_hints.show(main)}. Crea un proyecto con pypex new carpeta "
            "o indica el archivo del juego.",
        )
        return
    folder = main.parent
    trees = {}
    for path in [main, *sorted(p for p in folder.glob("*.py") if p.resolve() != main.resolve())]:
        try:
            trees[path] = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except SyntaxError as error:
            report.line(
                "error",
                f"{_hints.show(path)}, línea {error.lineno}: error de sintaxis ({error.msg}). "
                "Python no puede leer el archivo hasta que se corrija.",
            )
    if main not in trees:
        return
    errors = report.errors
    _check_run(report, trees[main], _hints.show(main))
    _check_functions(report, trees[main], _hints.show(main), _hints.PARAMETERS)
    for path in _scene_files(trees, folder):
        if path in trees and path != main:
            _check_functions(report, trees[path], _hints.show(path), _hints.SCENE_PARAMETERS)
    _check_resources(report, trees, folder)
    if report.errors > errors:
        report.line("omitido", "Prueba de arranque: corrige antes los errores de arriba.")
        return
    _check_start(report, main)


def _scene_files(trees: dict[Path, ast.Module], folder: Path) -> list[Path]:
    """Archivos del proyecto que se usan como escena: ``px.scene.switch(partida)``."""
    found = []
    for tree in trees.values():
        modules = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    modules[alias.asname or alias.name] = alias.name
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and node.args):
                continue
            call, first = node.func, node.args[0]
            if (isinstance(call, ast.Attribute) and call.attr in ("switch", "push")
                    and isinstance(first, ast.Name) and first.id in modules):
                path = folder / f"{modules[first.id]}.py"
                if path.is_file() and path not in found:
                    found.append(path)
    return found


def _check_run(report: Report, tree: ast.Module, where: str) -> None:
    modules = {"pypex"}
    functions = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules |= {alias.asname or alias.name for alias in node.names if alias.name == "pypex"}
        elif isinstance(node, ast.ImportFrom) and node.module == "pypex":
            functions |= {alias.asname or alias.name for alias in node.names if alias.name == "run"}
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        call = node.func
        if isinstance(call, ast.Attribute) and call.attr == "run":
            if isinstance(call.value, ast.Name) and call.value.id in modules:
                report.line("ok", f"{where} llama a px.run() en la línea {node.lineno}.")
                return
        if isinstance(call, ast.Name) and call.id in functions:
            report.line("ok", f"{where} llama a run() en la línea {node.lineno}.")
            return
    report.line(
        "error",
        f"{where} no llama a px.run(): sin eso no se abre ninguna ventana. "
        'Añade al final:\npx.run("Mi juego", 640, 480)',
    )


def _passes_game(tree: ast.Module) -> bool:
    """``px.run(game=...)``: las funciones no están en el archivo, sino en ese objeto."""
    return any(
        isinstance(node, ast.Call)
        and getattr(node.func, "attr", getattr(node.func, "id", None)) == "run"
        and any(keyword.arg == "game" for keyword in node.keywords)
        for node in ast.walk(tree)
    )


def _accepts(arguments: ast.arguments, count: int) -> bool:
    positional = arguments.posonlyargs + arguments.args
    required = len(positional) - len(arguments.defaults)
    keyword_only = any(default is None for default in arguments.kw_defaults)
    return not keyword_only and required <= count and (
        count <= len(positional) or arguments.vararg is not None
    )


def _check_functions(
    report: Report, tree: ast.Module, where: str, table: dict[str, str]
) -> None:
    defined = {
        node.name: node for node in tree.body
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    good = True
    for name, node in defined.items():
        expected = table.get(name)
        if expected is None or expected == "...":
            continue
        count = len(expected.split(", ")) if expected else 0
        if not _accepts(node.args, count):
            good = False
            wanted = f"recibir {expected}" if expected else "definirse sin parámetros"
            report.line(
                "error",
                f"{where}, línea {node.lineno}: {name} debe {wanted} "
                f"(escribe def {name}({expected}):); está escrita como "
                f"{name}({ast.unparse(node.args)}).",
            )
    missing = [name for name in table if name not in defined]
    for name, node in defined.items():
        wanted = _hints.similar(name, missing, table)
        if wanted is not None:
            good = False
            notice = _hints.similar_notice(name, wanted, f"{where}, línea {node.lineno}")
            report.notices.add(notice)
            report.line("aviso", notice.removeprefix("PyPex: aviso: "))
    used = [name for name in table if name in defined]
    if good:
        if table is _hints.PARAMETERS:
            if used:
                found = ", ".join(used)
            elif _passes_game(tree):
                found = "las del objeto indicado en game="
            else:
                found = "ninguna (el juego no hará nada)"
            report.line("ok", f"Funciones de PyPex: {found}.")
        else:
            found = ", ".join(used) if used else "ninguna"
            report.line("ok", f"Escena {where}: {found}.")


def _resource_calls(tree: ast.Module):
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call) or not node.args:
            continue
        call = node.func
        name = call.attr if isinstance(call, ast.Attribute) else getattr(call, "id", None)
        if name in LOADERS:
            yield LOADERS[name], node
        elif name == "load" and isinstance(call, ast.Attribute):
            owner = call.value
            owner_name = owner.attr if isinstance(owner, ast.Attribute) else getattr(owner, "id", "")
            if owner_name == "tilemap":
                yield MAP, node


def _pattern(node: ast.JoinedStr) -> re.Pattern[str]:
    parts = []
    for value in node.values:
        if isinstance(value, ast.Constant) and isinstance(value.value, str):
            parts.append(re.escape(value.value))
        else:
            parts.append("[^/]*")
    return re.compile("".join(parts))


def _check_resources(report: Report, trees: dict[Path, ast.Module], folder: Path) -> None:
    from . import tilemap

    files = [path.relative_to(folder).as_posix() for path in _hints._files(folder)]
    checked = unknown = 0
    problems = False
    calls = [
        (_hints.show(path), kind, node)
        for path, tree in trees.items() for kind, node in _resource_calls(tree)
    ]
    for where, kind, node in calls:
        argument = node.args[0]
        if isinstance(argument, ast.Constant) and isinstance(argument.value, str):
            names = [argument.value] if (folder / argument.value).is_file() else []
            shown = repr(argument.value)
        elif isinstance(argument, ast.JoinedStr):
            pattern = _pattern(argument)
            names = [name for name in files if pattern.fullmatch(name)]
            shown = ast.unparse(argument)
        else:
            unknown += 1
            continue
        checked += 1
        if not names:
            problems = True
            hint = (
                _hints.did_you_mean(folder, argument.value)
                if isinstance(argument, ast.Constant) else ""
            )
            report.line(
                "error",
                f"{where}, línea {node.lineno}: no existe {kind} {shown} en "
                f"{_hints.show(folder)}.{hint}",
            )
            continue
        if kind != MAP:
            continue
        for name in names:
            try:
                tilemap._rows((folder / name).read_text(encoding="utf-8"), repr(name))
            except (ValueError, UnicodeDecodeError) as error:
                problems = True
                report.line("error", f"{name}: {error}")
    if not problems:
        text = (
            f"Recursos con nombre fijo: {_count(checked, 'comprobado', 'comprobados')}; todos existen."
            if checked else "Recursos con nombre fijo: ninguno."
        )
        if unknown:
            text += f" Otros {unknown} se calculan al ejecutar y se prueban al arrancar."
        report.line("ok", text)


def _check_start(report: Report, main: Path) -> None:
    command = [
        sys.executable, "-m", "pypex", "run", str(main),
        "--headless", "--frames", str(START_FRAMES),
    ]
    env = {**os.environ, "PYGAME_HIDE_SUPPORT_PROMPT": "1"}
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=START_TIMEOUT, env=env
        )
    except subprocess.TimeoutExpired:
        report.line(
            "error",
            f"El juego no terminó {START_FRAMES} fotogramas en {START_TIMEOUT} s sin pantalla. "
            "¿Espera algo en load(), como input()?",
        )
        return
    notices = [
        line.removeprefix("PyPex: aviso: ")
        for line in result.stderr.splitlines()
        if line.startswith("PyPex: aviso: ") and line not in report.notices
    ]
    if result.returncode != 0:
        tail = "\n".join(result.stderr.strip().splitlines()[-12:])
        report.line(
            "error",
            f"El juego falla al arrancar sin pantalla ({START_FRAMES} fotogramas). "
            f"Lo último que dijo:\n{tail}",
        )
        return
    report.line("ok", f"Arranca y dibuja {START_FRAMES} fotogramas sin pantalla sin errores.")
    for notice in notices:
        report.line("aviso", notice)
