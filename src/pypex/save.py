# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Guardar partidas y opciones (desde 0.7, D-056).

::

    def load():
        global record
        record = px.save.read("record", 0)

    def quit():
        px.save.write("record", record)

Lo guardado es lo que admite JSON: números, textos, ``True``, ``False``,
``None``, listas y diccionarios con claves de texto. Va a una carpeta del
usuario con el nombre del juego (el título de ``px.run``): en Linux,
``~/.local/share/<juego>``; en Windows, ``%APPDATA%\\<juego>``. Con
``pypex run --headless`` y ``pypex doctor`` se usa una carpeta temporal, para
no tocar las partidas de verdad; ``PYPEX_SAVE_DIR`` elige otra carpeta.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Any

from ._export import RESERVED, safe_name

__all__ = ["exists", "get_folder", "read", "remove", "write"]

_folder: Path | None = None
_temporary = False
_BAD_NAME = re.compile(r'[\\/:*?"<>|\x00-\x1f]')


def _user_data() -> Path:
    if sys.platform == "win32":
        return Path(os.environ.get("APPDATA") or Path.home() / "AppData" / "Roaming")
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support"
    return Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share")


def _require(name: str) -> Path:
    if _folder is None:
        raise RuntimeError(
            f"px.save.{name} solo funciona con el juego en marcha: llámalo en load() o después."
        )
    return _folder


def _file(name: object, function: str) -> Path:
    folder = _require(function)
    if not isinstance(name, str):
        raise TypeError(f"El nombre del guardado es texto, como \"partida\"; se recibió {name!r}.")
    if (not name.strip() or name.startswith(".") or name.endswith((".", " ")) or _BAD_NAME.search(name)
            or RESERVED.match(name)):
        raise ValueError(
            f"Nombre de guardado no válido: {name!r}. Usa un nombre simple, como \"partida\" "
            "o \"opciones.json\", sin carpetas ni los caracteres \\ / : * ? \" < > |, que no "
            "termine en punto o espacio y que no sea un nombre reservado de Windows (con, aux, nul…)."
        )
    return folder / name


def write(name: str, data: Any) -> None:
    """Guarda ``data`` en el archivo ``name`` de la carpeta de guardado.

    Escribe primero a un archivo temporal y lo renombra: si el juego se cierra a
    medias, queda la versión anterior entera.
    """
    path = _file(name, "write")
    try:
        text = json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)
    except (TypeError, ValueError) as error:
        raise TypeError(
            f"px.save.write no puede guardar {type(data).__name__}: solo números, textos, "
            "True, False, None, listas y diccionarios con claves de texto (lo que admite JSON). "
            f"Detalle: {error}"
        ) from None
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.tmp")
    temporary.write_text(text + "\n", encoding="utf-8")
    os.replace(temporary, path)


def read(name: str, default: Any = None) -> Any:
    """Lo guardado en ``name``, o ``default`` si aún no existe."""
    path = _file(name, "read")
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as error:
        raise ValueError(
            f"El guardado {path} está dañado y no se puede leer ({error}). Bórralo con "
            f"px.save.remove({name!r}) o arréglalo a mano."
        ) from None


def exists(name: str) -> bool:
    """``True`` si hay algo guardado en ``name``."""
    return _file(name, "exists").is_file()


def remove(name: str) -> bool:
    """Borra ``name``; ``True`` si existía."""
    path = _file(name, "remove")
    if not path.is_file():
        return False
    path.unlink()
    return True


def get_folder() -> str:
    """La carpeta donde se guarda (puede no existir hasta el primer ``write``)."""
    return str(_require("get_folder"))


def _open(title: str, headless: bool) -> None:
    global _folder, _temporary
    chosen = os.environ.get("PYPEX_SAVE_DIR")
    if chosen:
        _folder, _temporary = Path(chosen).expanduser().resolve(), False
    elif headless:
        _folder, _temporary = Path(tempfile.mkdtemp(prefix="pypex-save-")), True
    else:
        _folder, _temporary = _user_data() / safe_name(title), False


def _close() -> None:
    global _folder, _temporary
    if _temporary and _folder is not None:
        shutil.rmtree(_folder, ignore_errors=True)
    _folder, _temporary = None, False
