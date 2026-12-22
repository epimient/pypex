# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Pistas para los mensajes de error: nombres parecidos y dónde está el fallo.

Módulo interno (desde 0.4, D-037). No forma parte de la API del juego.
"""

from __future__ import annotations

import difflib
import inspect
import linecache
import sys
import traceback
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

ENGINE = Path(__file__).resolve().parent
MAX_FILES = 5000
SKIPPED_FOLDERS = {"__pycache__", "venv", "env", "node_modules"}


def show(path: str | Path) -> str:
    """Ruta relativa a la carpeta actual si está dentro; si no, completa."""
    path = Path(path)
    try:
        return path.resolve().relative_to(Path.cwd().resolve()).as_posix()
    except ValueError:
        return str(path)


def _files(root: Path) -> Iterator[Path]:
    count = 0
    stack = [root]
    while stack and count < MAX_FILES:
        folder = stack.pop()
        try:
            entries = sorted(folder.iterdir())
        except OSError:
            continue
        for entry in entries:
            if entry.name.startswith(".") or entry.name in SKIPPED_FOLDERS:
                continue
            if entry.is_dir():
                stack.append(entry)
            elif entry.is_file():
                count += 1
                yield entry


def did_you_mean(root: Path, requested: str | Path) -> str:
    """« ¿Quisiste decir 'assets/grass.png'?» si hay un archivo de nombre parecido."""
    requested = Path(requested).expanduser()
    if requested.is_absolute():
        folder = requested.parent
        if not folder.is_dir():
            return ""
        names = [entry.name for entry in folder.iterdir() if entry.is_file()]
        match = difflib.get_close_matches(requested.name, names, n=1, cutoff=0.6)
        return f" ¿Quisiste decir '{(folder / match[0]).as_posix()}'?" if match else ""
    candidates = [entry.relative_to(root).as_posix() for entry in _files(root)]
    match = difflib.get_close_matches(requested.as_posix(), candidates, n=1, cutoff=0.6)
    return f" ¿Quisiste decir {match[0]!r}?" if match else ""


# --- Funciones del juego -----------------------------------------------------

PARAMETERS = {
    "load": "",
    "update": "dt",
    "draw": "",
    "keypressed": "key",
    "keyreleased": "key",
    "mousepressed": "x, y, button",
    "mousereleased": "x, y, button",
    # Desde 0.10 (D-070).
    "mousemoved": "x, y, dx, dy",
    # Desde 0.6 (D-053).
    "textinput": "text",
    "wheelmoved": "x, y",
    "quit": "",
    # Desde 0.7 (D-059).
    "gamepadpressed": "gamepad, button",
    "gamepadreleased": "gamepad, button",
    "gamepadadded": "gamepad",
    "gamepadremoved": "gamepad",
    # Desde 0.13 (D-079).
    "actionpressed": "action",
    "actionreleased": "action",
}
# Una escena (desde 0.5) puede tener además estas; enter acepta lo que se le pase.
SCENE_PARAMETERS = {**PARAMETERS, "enter": "...", "leave": "", "pause": "", "resume": ""}


def _where(function: Callable[..., Any]) -> str:
    code = getattr(function, "__code__", None)
    if code is None:
        return ""
    return f"{show(code.co_filename)}, línea {code.co_firstlineno}"


def check_parameters(
    callbacks: dict[str, Callable[..., Any]], table: dict[str, str] = PARAMETERS
) -> None:
    """``TypeError`` en español si una función no acepta lo que PyPex le pasará."""
    for name, function in callbacks.items():
        expected = table[name]
        if expected == "...":
            continue  # enter recibe lo que el juego le pase a switch o push
        try:
            signature = inspect.signature(function)
        except (TypeError, ValueError):
            continue  # funciones de C u objetos sin firma: no se puede comprobar
        count = len(expected.split(", ")) if expected else 0
        try:
            signature.bind(*([None] * count))
        except TypeError:
            where = _where(function)
            place = f" en {where}" if where else ""
            wanted = f"recibir {expected}" if expected else "definirse sin parámetros"
            raise TypeError(
                f"{name} debe {wanted} (escribe def {name}({expected}):); "
                f"tu juego la define como {name}{signature}{place}."
            ) from None


def _normalized(name: str) -> str:
    return name.replace("_", "").lower()


def similar(
    name: str, missing: list[str], table: dict[str, str] = PARAMETERS
) -> str | None:
    """La función de PyPex que falta y a la que ``name`` se parece, si hay una."""
    if name in table or name.startswith("_"):
        return None
    for wanted in missing:
        if _normalized(name) == wanted:
            return wanted
    # Parecidos aproximados solo con las funciones de siempre: enter, leave,
    # pause y resume se parecen a nombres españoles normales (resumen, entra).
    fuzzy = [wanted for wanted in missing if wanted in PARAMETERS]
    match = difflib.get_close_matches(name.lower(), fuzzy, n=1, cutoff=0.85)
    return match[0] if match else None


def similar_notice(name: str, wanted: str, where: str) -> str:
    place = f"{where}: " if where else ""
    parameters = SCENE_PARAMETERS[wanted]
    return (
        f"PyPex: aviso: {place}la función {name} se parece a {wanted}, pero "
        f"PyPex solo llama a {wanted}. ¿Querías escribir def {wanted}({parameters}):?"
    )


def similar_names(
    names: dict[str, Any], defined: set[str], table: dict[str, str] = PARAMETERS
) -> list[str]:
    """Avisos para funciones cuyo nombre se parece a una de PyPex que falta."""
    missing = [name for name in table if name not in defined]
    notices = []
    for name, value in names.items():
        if not (inspect.isfunction(value) or inspect.ismethod(value)):
            continue
        wanted = similar(name, missing, table)
        if wanted is not None:
            notices.append(similar_notice(name, wanted, _where(value)))
    return notices


# --- Dónde está el error -----------------------------------------------------


def _inside(file: Path, folder: Path) -> bool:
    return folder == file.parent or folder in file.parents


def game_frame(error: BaseException, folder: Path) -> str:
    """Línea del juego que llevó al error, si el error salió del motor u otra biblioteca.

    Si la traza ya termina en el juego, Python la muestra bien y no hace falta.
    """
    frames = list(traceback.walk_tb(error.__traceback__))
    found = None
    last_is_game = False
    for frame, line in frames:
        try:
            file = Path(frame.f_code.co_filename).resolve()
        except (OSError, ValueError):
            last_is_game = False
            continue
        last_is_game = _inside(file, folder) and not _inside(file, ENGINE)
        if last_is_game:
            found = (file, line, frame.f_code.co_name)
    if found is None or last_is_game:
        return ""
    file, line, function = found
    source = linecache.getline(str(file), line).strip()
    text = f"En tu juego: {show(file)}, línea {line}, en {function}()"
    return f"{text}:\n    {source}" if source else text


def members_notice(error: BaseException) -> str:
    """Con una errata en un objeto de PyPex (``world.new_body``), qué tiene y dónde está lo pedido."""
    if not isinstance(error, AttributeError) or error.name is None:
        return ""
    kind = type(error.obj)
    module = sys.modules.get(kind.__module__)
    if not kind.__module__.startswith("pypex.") or module is None:
        return ""
    public = sorted(name for name in dir(error.obj) if not name.startswith("_"))
    text = f"Un {kind.__name__} de PyPex tiene: {', '.join(public)}."
    if error.name in getattr(module, "__all__", ()):
        short = kind.__module__.removeprefix("pypex.")
        text += f" {error.name} es una función: px.{short}.{error.name}({kind.__name__.lower()}, …)."
    return text


def annotate(error: BaseException, folder: Path) -> None:
    """Añade al final de la traza la línea del juego y otras pistas (Python 3.11 o posterior)."""
    for note in (members_notice(error), game_frame(error, folder)):
        if note and hasattr(error, "add_note") and note not in getattr(error, "__notes__", ()):
            error.add_note(note)
