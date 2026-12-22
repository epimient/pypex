# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""``pypex mcp`` (desde 0.14, D-082): PyPex como herramientas para un agente de IA.

Servidor del Model Context Protocol por entrada y salida estándar: un mensaje
JSON-RPC por línea. Atiende la versión 2026-07-28 (sin saludo inicial) y las
anteriores, que empiezan con ``initialize``. Solo biblioteca estándar.

Los juegos se ejecutan siempre en otro proceso: así un ``print`` del juego no
se mezcla con el protocolo y un cuelgue no detiene el servidor.
"""

from __future__ import annotations

import base64
import inspect
import json
import os
import re
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any, BinaryIO

import pypex

from . import _hints

MODERN = ["2026-07-28"]
LEGACY = ["2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05"]
META = "io.modelcontextprotocol/"
TIMEOUT = 90  # segundos; doctor ya limita a 60 su prueba de arranque
MAX_FRAMES = 3600  # un minuto de juego
MAX_RESULTS = 12
MAX_KEYS = 200

INSTRUCTIONS = (
    "PyPex es un motor 2D en Python. Un juego es un main.py con funciones load(), update(dt) y "
    "draw() y una llamada final a px.run(). Antes de usar una función, compruébala con «api»: no "
    "supongas nombres de Pygame ni de LÖVE. Después de cada cambio usa «doctor» y mira el "
    "resultado con «run», que devuelve una captura."
)

FOLDER = {"type": "string", "description": "Carpeta del juego, relativa a la carpeta del servidor."}


def _tool(name: str, title: str, description: str, properties: dict, required: list[str], **hints: bool) -> dict:
    return {
        "name": name, "title": title, "description": description,
        "inputSchema": {
            "type": "object", "properties": properties, "required": required, "additionalProperties": False,
        },
        "annotations": {"openWorldHint": False, **hints},
    }


TOOLS = [
    _tool(
        "api", "Consultar la API",
        "Firma y explicación de las funciones de la versión de PyPex instalada. Busca por nombre "
        "(«graphics.print», «Sprite») o por palabras («sonido bucle»). Sin query, lista todo.",
        {"query": {"type": "string", "description": "Nombre o palabras; vacío para la lista completa."}}, [],
        readOnlyHint=True,
    ),
    _tool(
        "new", "Crear un juego",
        "Crea una carpeta con un juego mínimo que funciona. No toca una carpeta que ya tenga archivos.",
        {"folder": FOLDER}, ["folder"], readOnlyHint=False, destructiveHint=False,
    ),
    _tool(
        "doctor", "Revisar un juego",
        "Revisa el proyecto y lo arranca sin ventana: nombres y parámetros de las funciones, imágenes, "
        "sonidos y mapas que faltan y errores al empezar. Dice dónde está cada problema y cómo arreglarlo. "
        "Ejecuta el código del juego.",
        {"folder": FOLDER}, ["folder"], readOnlyHint=False,
    ),
    _tool(
        "run", "Ejecutar y capturar",
        "Ejecuta el juego sin ventana ni sonido durante unos fotogramas (60 = un segundo) y devuelve lo "
        "que imprimió y una captura del último. Con «keys» pulsa teclas en fotogramas concretos para "
        "jugar; sin «keys», enseña lo que se ve sin tocar nada. "
        "Ejecuta el código del juego.",
        {
            "folder": FOLDER,
            "frames": {
                "type": "integer", "minimum": 1, "maximum": MAX_FRAMES, "default": 60,
                "description": "Fotogramas antes de la captura.",
            },
            "seed": {"type": "integer", "description": "Fija el azar para repetir la misma partida."},
            "keys": {
                "type": "array", "maxItems": MAX_KEYS, "items": {"type": "string"},
                "description": "Teclas como «tecla@N» (pulsa en el fotograma N y suelta en el siguiente) "
                "o «tecla@N+M» (la mantiene M fotogramas). Ejemplo: [\"right@1+120\", \"space@30\"]. "
                "Nombres de tecla como en px.keyboard.is_down: left, a, space, return, f1…",
            },
        },
        ["folder"], readOnlyHint=False,
    ),
]


class BadArguments(Exception):
    """Argumentos que el agente puede corregir; el mensaje se le devuelve."""


# --- api ---------------------------------------------------------------------


def _signature(value: Any) -> str:
    try:
        return re.sub(r"(: |-> )'([^']*)'", r"\1\2", str(inspect.signature(value)))  # tipos sin comillas
    except (TypeError, ValueError):
        return ""


def _api() -> Iterator[tuple[str, str]]:
    """(firma, explicación) de todo lo público, leído del propio motor."""
    for name, parameters in _hints.PARAMETERS.items():
        yield f"{name}({parameters})", "Función que escribes tú en main.py; PyPex la llama (px.run)."
    for name in pypex.__all__:
        value = getattr(pypex, name)
        if not inspect.ismodule(value):
            yield from _members(f"px.{name}", value)
            continue
        # Los objetos que devuelven las funciones (World, ParticleSystem) también son API (D-045).
        returned = {
            inner for inner, member in vars(value).items()
            if inspect.isclass(member) and member.__module__.startswith("pypex.") and member is not pypex.Rect
        }
        for inner in sorted({*value.__all__, *returned}):
            yield from _members(f"px.{name}.{inner}", getattr(value, inner))


def _members(name: str, value: Any) -> Iterator[tuple[str, str]]:
    if not inspect.isclass(value):
        yield name + _signature(value), inspect.getdoc(value) or ""
        return
    # px.Rect se construye a mano; las demás clases las devuelve una función.
    yield name + (_signature(value) if value is pypex.Rect else ""), inspect.getdoc(value) or ""
    for inner, member in vars(value).items():
        if inner.startswith("_"):
            continue
        if isinstance(member, property):
            yield f"{name}.{inner}", inspect.getdoc(member) or ""
        elif callable(member):
            yield f"{name}.{inner}{_signature(member).replace('(self, ', '(').replace('(self)', '()')}", (
                inspect.getdoc(member) or ""
            )


def _search_api(query: str) -> str:
    entries = list(_api())
    words = query.lower().removeprefix("px.").split()
    if not words:
        return "\n".join(f"{name}  — {doc.partition(chr(10))[0]}" for name, doc in entries)

    def score(entry: tuple[str, str]) -> int:
        name = entry[0].partition("(")[0].lower().removeprefix("px.")
        text = f"{entry[0]} {entry[1]}".lower()
        if not all(word in text for word in words):
            return 0
        exact = name == words[0] or name.endswith("." + words[0])
        return 1 + 4 * exact + 2 * all(word in name for word in words)

    found = sorted((e for e in entries if score(e)), key=score, reverse=True)
    if not found:
        return f"Nada en PyPex {pypex.__version__} coincide con «{query}». Llama a «api» sin query para ver la lista."
    text = "\n\n".join(f"{name}\n{doc}".rstrip() for name, doc in found[:MAX_RESULTS])
    rest = [name for name, _ in found[MAX_RESULTS:]]
    return text + ("\n\nTambién coinciden: " + ", ".join(rest) if rest else "")


# --- Órdenes de pypex en otro proceso -----------------------------------------


def _folder(root: Path, arguments: dict) -> Path:
    text = arguments.get("folder")
    if not isinstance(text, str) or not text or "\0" in text:
        raise BadArguments("falta «folder», la carpeta del juego.")
    folder = (root / text).resolve()
    if not folder.is_relative_to(root):
        raise BadArguments(f"{text!r} está fuera de {root}, la carpeta en la que trabaja este servidor.")
    return folder


def _number(arguments: dict, name: str) -> int | None:
    value = arguments.get(name)
    if value is not None and type(value) is not int:
        raise BadArguments(f"«{name}» debe ser un entero; se recibió {value!r}.")
    return value


def _keys(arguments: dict) -> list[str]:
    keys = arguments.get("keys", [])
    if not isinstance(keys, list) or len(keys) > MAX_KEYS or not all(isinstance(k, str) for k in keys):
        raise BadArguments(f"«keys» es una lista de hasta {MAX_KEYS} textos como \"space@30\".")
    return keys


def _pypex(root: Path, *command: str) -> tuple[str, bool]:
    """Salida de ``pypex …`` y si falló. Las partidas guardadas van a una carpeta temporal."""
    with tempfile.TemporaryDirectory() as saves:
        env = {**os.environ, "PYTHONUTF8": "1", "PYPEX_SAVE_DIR": saves}
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pypex", *command], cwd=root, env=env, timeout=TIMEOUT,
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                encoding="utf-8", errors="replace",
            )
        except subprocess.TimeoutExpired:
            return f"No terminó en {TIMEOUT} s y se ha cerrado. ¿Hay un bucle sin fin o demasiados fotogramas?", True
    return result.stdout.strip(), result.returncode != 0


def _call(root: Path, name: str, arguments: dict) -> dict:
    unknown = set(arguments) - set(next(t for t in TOOLS if t["name"] == name)["inputSchema"]["properties"])
    if unknown:
        raise BadArguments(f"«{name}» no tiene {', '.join(sorted(unknown))}.")
    if name == "api":
        query = arguments.get("query", "")
        if not isinstance(query, str):
            raise BadArguments("«query» debe ser un texto.")
        return _text(_search_api(query))
    folder = _folder(root, arguments)
    if name != "run":
        return _text(*_pypex(root, name, str(folder)))

    frames = _number(arguments, "frames")
    frames = 60 if frames is None else frames
    if not 1 <= frames <= MAX_FRAMES:
        raise BadArguments(f"«frames» va de 1 a {MAX_FRAMES}; se recibió {frames}.")
    seed = _number(arguments, "seed")
    with tempfile.TemporaryDirectory() as temporary:
        image = Path(temporary) / "captura.png"
        command = ["run", str(folder), "--headless", "--frames", str(frames), "--screenshot", str(image)]
        if seed is not None:
            command.append(f"--seed={seed}")
        command += [f"--press={key}" for key in _keys(arguments)]  # con «=», nunca se lee como opción
        output, failed = _pypex(root, *command)
        result = _text(output or f"Sin errores en {frames} fotogramas; el juego no imprimió nada.", failed)
        if image.is_file():
            data = base64.b64encode(image.read_bytes()).decode("ascii")
            result["content"].append({"type": "image", "data": data, "mimeType": "image/png"})
    return result


def _text(text: str, failed: bool = False) -> dict:
    return {"content": [{"type": "text", "text": text}], "isError": failed}


# --- Protocolo ----------------------------------------------------------------


def _error(code: int, message: str, data: dict | None = None) -> dict:
    return {"error": {"code": code, "message": message, **({"data": data} if data else {})}}


def _answer(root: Path, method: str, params: dict) -> dict:
    """``{"result": …}`` o ``{"error": …}`` para una petición."""
    server = {"name": "pypex", "title": "PyPex", "version": pypex.__version__}
    meta = params.get("_meta")
    version = meta.get(META + "protocolVersion") if isinstance(meta, dict) else None
    if version is not None and version not in MODERN:
        return _error(-32022, "Unsupported protocol version", {"supported": MODERN, "requested": version})

    cache = {"ttlMs": 3_600_000, "cacheScope": "public"}
    if method == "initialize":  # clientes anteriores a 2026-07-28
        asked = params.get("protocolVersion")
        result: dict = {
            "protocolVersion": asked if asked in LEGACY else LEGACY[0],
            "capabilities": {"tools": {}}, "serverInfo": server, "instructions": INSTRUCTIONS,
        }
    elif method == "server/discover":
        result = {
            "supportedVersions": MODERN, "capabilities": {"tools": {}}, "instructions": INSTRUCTIONS, **cache,
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS, **cache}
    elif method == "tools/call":
        name, arguments = params.get("name"), params.get("arguments") or {}
        if name not in [tool["name"] for tool in TOOLS] or not isinstance(arguments, dict):
            return _error(-32602, f"Unknown tool or bad arguments: {name!r}")
        try:
            result = _call(root, name, arguments)
        except BadArguments as error:
            result = _text(f"PyPex: {error}", True)
    else:
        return _error(-32601, f"Method not found: {method}")
    return {"result": {"resultType": "complete", **result, "_meta": {META + "serverInfo": server}}}


def _handle(root: Path, line: bytes) -> dict | None:
    """Respuesta a una línea, o ``None`` si es una notificación."""
    try:
        message = json.loads(line)
    except ValueError:
        return {"jsonrpc": "2.0", "id": None, **_error(-32700, "Parse error")}
    if not isinstance(message, dict) or not isinstance(message.get("method"), str):
        return {"jsonrpc": "2.0", "id": None, **_error(-32600, "Invalid request")}
    if "id" not in message:
        return None
    params = message.get("params") or {}
    if not isinstance(params, dict):
        answer = _error(-32602, "Invalid params")
    else:
        try:
            answer = _answer(root, message["method"], params)
        except Exception as error:  # el servidor sigue vivo; el detalle, por stderr
            print(f"PyPex mcp: {type(error).__name__}: {error}", file=sys.stderr)
            answer = _error(-32603, f"Internal error: {type(error).__name__}")
    return {"jsonrpc": "2.0", "id": message["id"], **answer}


def serve(root: Path, source: BinaryIO, target: BinaryIO) -> int:
    """Atiende peticiones hasta que el cliente cierra la entrada."""
    # shortcut: una petición cada vez y sin cancelar; hilos si un cliente lo necesita.
    root = root.resolve()
    for line in source:
        if line.strip() and (answer := _handle(root, line)) is not None:
            target.write(json.dumps(answer).encode("ascii") + b"\n")
            target.flush()
    return 0
