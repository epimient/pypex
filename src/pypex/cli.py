# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Comando ``pypex`` (desde 0.4, D-036): crear, ejecutar y revisar juegos.

::

    pypex new mi_juego          # crea una carpeta con un juego mínimo
    pypex run [carpeta]         # ejecuta main.py
    pypex doctor [carpeta]      # revisa el entorno y el proyecto
    pypex export [carpeta]      # el juego en una carpeta que se abre sin Python (desde 0.6)
    pypex mcp [carpeta]         # herramientas para un agente de IA (desde 0.14)
    pypex version               # versiones para pedir ayuda

``python -m pypex …`` hace lo mismo. Los comandos van en inglés y los
mensajes en español (A-011). Solo usa la biblioteca estándar.
"""

from __future__ import annotations

import argparse
import contextlib
import cProfile
import os
import pstats
import random
import runpy
import subprocess
import sys
import time
import traceback
from collections.abc import Iterator, Sequence
from importlib import resources
from pathlib import Path

__all__ = ["main"]

WATCHED = {
    ".py", ".png", ".jpg", ".jpeg", ".bmp", ".gif", ".wav", ".ogg", ".mp3",
    ".txt", ".ttf", ".otf", ".json",
}
WATCH_INTERVAL = 0.5  # segundos entre revisiones de --watch
PROFILE_ROWS = 15

# argparse trae sus textos en inglés; se traducen solo mientras se usa aquí.
SPANISH = {
    "usage: ": "uso: ",
    "positional arguments": "argumentos",
    "options": "opciones",
    "optional arguments": "opciones",
    "show this help message and exit": "muestra esta ayuda y termina",
    "%(prog)s: error: %(message)s\n": "%(prog)s: error: %(message)s\n",
    "unrecognized arguments: %s": "opciones desconocidas: %s",
    "the following arguments are required: %s": "falta indicar: %s",
    "expected one argument": "falta el valor",
    "argument %(argument_name)s: %(message)s": "%(argument_name)s: %(message)s",
    "invalid choice: %(value)r (choose from %(choices)s)":
        "orden desconocida: %(value)r (elige entre %(choices)s)",
    "invalid choice: %(value)r": "orden desconocida: %(value)r",
    "ambiguous option: %(option)s could match %(matches)s":
        "opción ambigua: %(option)s puede ser %(matches)s",
}


@contextlib.contextmanager
def _spanish_argparse() -> Iterator[None]:
    original = argparse._  # type: ignore[attr-defined]
    argparse._ = lambda text: SPANISH.get(text, text)  # type: ignore[attr-defined]
    try:
        yield
    finally:
        argparse._ = original  # type: ignore[attr-defined]


def _positive(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        value = 0
    if value <= 0:
        raise argparse.ArgumentTypeError(f"debe ser un entero positivo; se recibió {text!r}")
    return value


def _integer(text: str) -> int:
    try:
        return int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"debe ser un entero; se recibió {text!r}") from None


def _press(text: str) -> tuple[str, int, int]:
    """``tecla@N`` o ``tecla@N+M``: pulsa en el fotograma N y suelta M después (1 si falta)."""
    from . import keyboard

    key, _, when = text.rpartition("@")
    start, _, length = when.partition("+")
    try:
        frame, frames = int(start), int(length or 1)
    except ValueError:
        raise argparse.ArgumentTypeError(
            f"usa tecla@fotograma o tecla@fotograma+duración, como space@30 o right@10+60; se recibió {text!r}"
        ) from None
    try:
        keyboard._code(key)
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error)) from None
    if frame < 1 or frames < 1:
        raise argparse.ArgumentTypeError(f"el fotograma y la duración empiezan en 1; se recibió {text!r}")
    return key, frame, frames


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pypex",
        description="PyPex: crea, ejecuta y revisa juegos 2D en Python.",
        epilog="Ayuda de cada orden: pypex run -h. También: python -m pypex …",
    )
    commands = parser.add_subparsers(dest="command", title="órdenes", metavar="orden")

    new = commands.add_parser("new", help="crea una carpeta con un juego mínimo que funciona")
    new.add_argument("folder", metavar="carpeta", help="carpeta nueva o vacía")

    run = commands.add_parser("run", help="ejecuta main.py de una carpeta")
    run.add_argument(
        "target", nargs="?", default=".", metavar="carpeta",
        help="carpeta con main.py o un archivo .py (por defecto, la actual)",
    )
    run.add_argument("--watch", action="store_true", help="reinicia el juego al guardar un archivo")
    run.add_argument("--stats", action="store_true", help="FPS y milisegundos encima del juego")
    run.add_argument(
        "--profile", action="store_true",
        help="al cerrar, lista las funciones del juego que más tiempo usaron",
    )
    run.add_argument("--frames", type=_positive, metavar="N", help="cierra tras N fotogramas")
    run.add_argument(
        "--headless", action="store_true",
        help="sin ventana ni sonido, con dt fijo de 1/60 s (pruebas y agentes)",
    )
    run.add_argument("--screenshot", metavar="archivo.png", help="guarda el último fotograma")
    run.add_argument("--seed", type=_integer, metavar="N", help="fija el azar (random.seed)")
    run.add_argument(
        "--press", type=_press, action="append", default=[], metavar="tecla@N[+M]",
        help="pulsa una tecla en el fotograma N durante M fotogramas (1 si falta); se repite",
    )

    doctor = commands.add_parser("doctor", help="revisa el entorno y, si se indica, un proyecto")
    doctor.add_argument("folder", nargs="?", metavar="carpeta", help="carpeta del juego")

    export = commands.add_parser(
        "export", help="convierte el juego en una carpeta que se abre sin instalar Python"
    )
    export.add_argument(
        "folder", nargs="?", default=".", metavar="carpeta",
        help="carpeta del juego, con su main.py (por defecto, la actual)",
    )
    export.add_argument("--name", metavar="NOMBRE", help="nombre del ejecutable (por defecto, el título de px.run)")
    export.add_argument("--output", metavar="CARPETA", help="dónde dejarlo (por defecto, carpeta/exportado)")
    export.add_argument(
        "--console", action="store_true", help="en Windows, muestra la consola para ver errores"
    )

    mcp = commands.add_parser(
        "mcp", help="servidor MCP: un agente de IA consulta la API, revisa y ejecuta juegos"
    )
    mcp.add_argument(
        "folder", nargs="?", default=".", metavar="carpeta",
        help="carpeta en la que puede trabajar el agente (por defecto, la actual)",
    )

    commands.add_parser("version", help="versiones de PyPex, pygame-ce, SDL y Python")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Punto de entrada de ``pypex`` y de ``python -m pypex``; devuelve el código de salida."""
    with _spanish_argparse():
        parser = _parser()
        args = parser.parse_args(argv)
        if args.command is None:
            parser.print_help()
            return 0
    if args.command == "version":
        return _version()
    if args.command == "new":
        return _new(Path(args.folder))
    if args.command == "doctor":
        from . import _doctor

        return _doctor.doctor(Path(args.folder) if args.folder else None)
    if args.command == "mcp":
        return _mcp(Path(args.folder))
    if args.command == "export":
        return _export(args)
    return _run(args)


# --- export ------------------------------------------------------------------


def _export(args: argparse.Namespace) -> int:
    from . import _doctor, _export as exporter

    folder = Path(args.folder)
    print("Revisando el proyecto antes de exportar…")
    report = _doctor.Report()
    _doctor._project(report, folder)
    if report.errors:
        print("\nPyPex: corrige los errores de arriba y vuelve a exportar.", file=sys.stderr)
        return 1
    print(f"\nExportando para {exporter.platform_name().capitalize()} con PyInstaller "
          "(tarda un minuto)…")
    try:
        target = exporter.export(
            folder, args.name, Path(args.output) if args.output else None, args.console
        )
    except exporter.ExportError as error:
        print(f"PyPex: {error}", file=sys.stderr)
        return 1
    executable = target / (target.name.rsplit("-", 1)[0] + (".exe" if sys.platform == "win32" else ""))
    print(f"\nListo. En {target.parent}:")
    print(f"  {target.name}/      la carpeta del juego, con LICENCIAS/ y AVISOS.txt")
    print(f"  {target.name}.zip   para compartir o subir a itch.io")
    print(f'Ábrelo con: "{executable}"')
    return 0


# --- mcp ---------------------------------------------------------------------


def _mcp(folder: Path) -> int:
    from . import _mcp as server

    if not folder.is_dir():
        print(f"PyPex: no existe la carpeta {folder}.", file=sys.stderr)
        return 1
    if sys.stdin.isatty():
        print(
            "PyPex: este servidor lo abre un agente de IA, no una persona. Regístralo, por ejemplo:\n"
            "  claude mcp add pypex -- pypex mcp\nCtrl+C para salir.",
            file=sys.stderr,
        )
    try:
        return server.serve(folder, sys.stdin.buffer, sys.stdout.buffer)
    except KeyboardInterrupt:
        return 130


# --- version -----------------------------------------------------------------


def _version() -> int:
    import pygame

    import pypex

    sdl = ".".join(str(part) for part in pygame.get_sdl_version())
    print(
        f"PyPex {pypex.__version__} · pygame-ce {pygame.version.ver} · SDL {sdl}"
        f" · Python {sys.version.split()[0]} · {sys.platform}"
    )
    return 0


# --- new ---------------------------------------------------------------------


def _new(folder: Path) -> int:
    if folder.exists() and (not folder.is_dir() or any(folder.iterdir())):
        print(
            f"PyPex: {folder} ya existe y no está vacía; no se ha tocado nada. "
            "Elige otro nombre: pypex new otra_carpeta",
            file=sys.stderr,
        )
        return 1
    template = resources.files("pypex") / "plantilla"
    (folder / "assets").mkdir(parents=True, exist_ok=True)
    for name in ("main.py", "README.md", "AGENTS.md"):
        (folder / name).write_text((template / name).read_text(encoding="utf-8"), encoding="utf-8")
    _draw_player(folder / "assets" / "player.png")
    print(
        f"Creado {folder}: main.py, README.md, AGENTS.md y assets/player.png.\n"
        f"Ejecútalo con:  pypex run {_quoted(folder)}"
    )
    return 0


def _quoted(path: Path) -> str:
    text = str(path)
    return f'"{text}"' if " " in text else text


def _draw_player(path: Path) -> None:
    """Personaje de 32×32 dibujado con formas: la imagen de la plantilla."""
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    import pygame

    image = pygame.Surface((32, 32), pygame.SRCALPHA)
    pygame.draw.ellipse(image, (40, 40, 60, 90), (5, 26, 22, 6))  # sombra
    pygame.draw.rect(image, (255, 196, 64), (6, 4, 20, 22), border_radius=8)  # cuerpo
    pygame.draw.rect(image, (205, 140, 40), (6, 4, 20, 22), width=2, border_radius=8)
    for eye in (12, 20):
        pygame.draw.circle(image, (255, 255, 255), (eye, 13), 4)
        pygame.draw.circle(image, (30, 30, 50), (eye + 1, 13), 2)
    pygame.draw.line(image, (150, 80, 30), (13, 20), (19, 20), 2)  # boca
    pygame.image.save(image, str(path))


# --- run ---------------------------------------------------------------------


def _main_file(target: Path) -> Path | None:
    if target.is_dir():
        main = target / "main.py"
        if main.is_file():
            return main.resolve()
        print(
            f"PyPex: no hay main.py en {target}. Crea un proyecto con «pypex new carpeta» "
            "o indica el archivo: pypex run juego.py",
            file=sys.stderr,
        )
        return None
    if target.is_file():
        return target.resolve()
    print(f"PyPex: no existe {target}.", file=sys.stderr)
    return None


def _run(args: argparse.Namespace) -> int:
    main = _main_file(Path(args.target))
    if main is None:
        return 1
    if args.watch:
        return _watch(main, _child_command(main, args))
    return _run_game(main, args)


def _presses(presses: list[tuple[str, int, int]]) -> dict[int, list[tuple[int, int]]]:
    import pygame

    from . import keyboard

    found: dict[int, list[tuple[int, int]]] = {}
    for key, frame, frames in presses:
        code = keyboard._code(key)
        found.setdefault(frame, []).append((pygame.KEYDOWN, code))
        found.setdefault(frame + frames, []).append((pygame.KEYUP, code))
    return found


def _run_game(main: Path, args: argparse.Namespace) -> int:
    from . import _hints, core

    folder = main.parent
    if args.headless:
        os.environ["SDL_VIDEODRIVER"] = "dummy"
        os.environ["SDL_AUDIODRIVER"] = "dummy"
    screenshot = Path(args.screenshot).resolve() if args.screenshot else None
    core._options = core._Options(
        frames=args.frames, fixed_step=args.headless, screenshot=screenshot, stats=args.stats,
        presses=_presses(args.press),
    )
    if args.seed is not None:
        random.seed(args.seed)
    runs = core._runs
    saved_argv, saved_path = sys.argv[:], sys.path[:]
    sys.argv = [str(main)]
    sys.path.insert(0, str(folder))  # como «python main.py»: el juego importa sus módulos
    profiler = cProfile.Profile() if args.profile else None
    code = 0
    try:
        if profiler is not None:
            profiler.enable()
        runpy.run_path(str(main), run_name="__main__")
    except KeyboardInterrupt:
        code = 130
    except SystemExit as exit:
        code = exit.code if isinstance(exit.code, int) else (0 if exit.code is None else 1)
        if exit.code is not None and not isinstance(exit.code, int):
            print(exit.code, file=sys.stderr)
    except Exception as error:
        _print_error(error, folder, _hints)
        code = 1
    else:
        if core._runs == runs:
            print(
                f"PyPex: {_hints.show(main)} terminó sin llamar a px.run(), así que no se "
                "abrió ninguna ventana. Añade al final del archivo:\n\n"
                '    px.run("Mi juego", 640, 480)\n',
                file=sys.stderr,
            )
            code = 1
    finally:
        if profiler is not None:
            profiler.disable()
        core._options = core._Options()
        sys.argv, sys.path[:] = saved_argv, saved_path
    if profiler is not None:
        _profile_report(profiler, folder)
    return code


def _print_error(error: Exception, folder: Path, hints) -> None:
    """Traza completa, sin las líneas del lanzador (este módulo y runpy)."""
    launcher = {__file__, runpy.__file__, "<frozen runpy>"}
    tb = error.__traceback__
    while tb is not None and tb.tb_frame.f_code.co_filename in launcher:
        tb = tb.tb_next
    traceback.print_exception(type(error), error, tb)
    if not hasattr(error, "add_note"):  # Python 3.10: la nota se imprime aparte
        note = hints.game_frame(error, folder)
        if note:
            print(note, file=sys.stderr)


def _profile_report(profiler: cProfile.Profile, folder: Path) -> None:
    from . import _hints

    rows = []
    table = getattr(pstats.Stats(profiler), "stats", {})
    for (file, line, name), (_, calls, own, total, _) in table.items():
        try:
            path = Path(file).resolve()
        except (OSError, ValueError):
            continue
        if name == "<module>":
            continue  # el archivo entero: incluye todo el juego y no dice nada
        if _hints._inside(path, folder) and not _hints._inside(path, _hints.ENGINE):
            rows.append((total, own, calls, f"{_hints.show(path)}:{line} {name}"))
    rows.sort(reverse=True)
    print("\nFunciones de tu juego que más tiempo usaron (total incluye lo que llaman):")
    if not rows:
        print("  ninguna: el juego no llegó a ejecutar funciones propias.")
        return
    print(f"  {'llamadas':>9}  {'propio ms':>10}  {'total ms':>10}  función")
    for total, own, calls, where in rows[:PROFILE_ROWS]:
        print(f"  {calls:>9}  {own * 1000:>10.1f}  {total * 1000:>10.1f}  {where}")


# --- --watch -----------------------------------------------------------------


def _child_command(main: Path, args: argparse.Namespace) -> list[str]:
    command = [sys.executable, "-m", "pypex", "run", str(main)]
    for flag in ("stats", "profile", "headless"):
        if getattr(args, flag):
            command.append(f"--{flag}")
    for option in ("frames", "screenshot", "seed"):
        value = getattr(args, option)
        if value is not None:
            command += [f"--{option}", str(value)]
    for key, frame, frames in args.press:
        command += ["--press", f"{key}@{frame}+{frames}"]
    return command


def _snapshot(folder: Path, ignored: set[Path]) -> dict[Path, int]:
    from . import _hints

    found = {}
    for path in _hints._files(folder):
        if path.suffix.lower() in WATCHED and path.resolve() not in ignored:
            with contextlib.suppress(OSError):
                found[path] = path.stat().st_mtime_ns
    return found


def _stop(child: subprocess.Popen) -> None:
    if child.poll() is None:
        child.terminate()
        try:
            child.wait(timeout=3)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()


def _watch(main: Path, command: list[str]) -> int:
    """Reinicia el juego en un proceso nuevo cada vez que cambia un archivo (A-012)."""
    folder = main.parent
    ignored = set()
    if "--screenshot" in command:  # la captura la escribe el propio juego
        ignored.add(Path(command[command.index("--screenshot") + 1]).resolve())
    print(f"PyPex: vigilando {folder}. Ctrl+C para salir.", flush=True)
    seen = _snapshot(folder, ignored)
    child: subprocess.Popen | None = subprocess.Popen(command)
    try:
        while True:
            time.sleep(WATCH_INTERVAL)
            if child is not None and child.poll() is not None:
                state = "con un error" if child.returncode else "sin errores"
                print(
                    f"PyPex: el juego terminó {state}. Guarda un archivo para volver a "
                    "abrirlo o pulsa Ctrl+C para salir.",
                    flush=True,
                )
                child = None
            now = _snapshot(folder, ignored)
            if now == seen:
                continue
            time.sleep(0.2)  # un guardado puede tocar varios archivos: se reinicia una vez
            now = _snapshot(folder, ignored)
            changed = sorted(
                path.name for path in set(now) | set(seen) if now.get(path) != seen.get(path)
            )
            seen = now
            more = f" y {len(changed) - 3} más" if len(changed) > 3 else ""
            print(f"PyPex: cambió {', '.join(changed[:3])}{more}; reiniciando.", flush=True)
            if child is not None:
                _stop(child)
            child = subprocess.Popen(command)
    except KeyboardInterrupt:
        if child is not None:
            _stop(child)
        return 0
