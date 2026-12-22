# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""``pypex mcp`` (D-082): el servidor de verdad, en otro proceso, con mensajes reales."""

import base64
import io
import json
import subprocess
import sys

import pygame
import pytest

import pypex
from pypex import _mcp

MODERN = {"io.modelcontextprotocol/protocolVersion": "2026-07-28", "io.modelcontextprotocol/clientCapabilities": {}}


def talk(folder, *messages):
    """Envía los mensajes a ``pypex mcp`` y devuelve sus respuestas; cierra la entrada al acabar."""
    text = "".join((m if isinstance(m, str) else json.dumps({"jsonrpc": "2.0", **m})) + "\n" for m in messages)
    result = subprocess.run(
        [sys.executable, "-m", "pypex", "mcp", str(folder)], input=text.encode(), capture_output=True, timeout=100,
    )
    assert result.returncode == 0, result.stderr
    return [json.loads(line) for line in result.stdout.splitlines()]


def call(number, name, **arguments):
    return {"id": number, "method": "tools/call", "params": {"_meta": MODERN, "name": name, "arguments": arguments}}


def answer(root, name, /, **arguments):
    """Llama a una herramienta sin abrir otro servidor: ``(texto, falló)``."""
    out = io.BytesIO()
    line = json.dumps({"jsonrpc": "2.0", **call(1, name, **arguments)}).encode() + b"\n"
    _mcp.serve(root, io.BytesIO(line), out)
    result = json.loads(out.getvalue())["result"]
    return result["content"][0]["text"], result["isError"]


def test_modern_and_older_clients_can_connect(tmp_path):
    discover, listed, wrong, hello, ping, unknown, broken = talk(
        tmp_path,
        {"id": "a", "method": "server/discover", "params": {"_meta": MODERN}},
        {"id": 2, "method": "tools/list", "params": {"_meta": MODERN}},
        {"id": 3, "method": "tools/list", "params": {"_meta": {**MODERN, _mcp.META + "protocolVersion": "1900-01-01"}}},
        {"id": 4, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}}},
        {"method": "notifications/initialized"},  # sin respuesta
        {"id": 5, "method": "ping"},
        {"id": 6, "method": "resources/list"},
        "esto no es JSON",
    )
    assert discover["id"] == "a" and discover["result"]["supportedVersions"] == ["2026-07-28"]
    assert discover["result"]["resultType"] == "complete" and "ttlMs" in discover["result"]
    assert [tool["name"] for tool in listed["result"]["tools"]] == ["api", "new", "doctor", "run"]
    assert wrong["error"]["code"] == -32022 and wrong["error"]["data"]["supported"] == ["2026-07-28"]
    assert hello["result"]["protocolVersion"] == "2025-06-18"
    assert hello["result"]["serverInfo"]["version"] == pypex.__version__
    assert ping["id"] == 5 and unknown["error"]["code"] == -32601 and broken["error"]["code"] == -32700


def test_an_agent_creates_checks_and_sees_a_game(tmp_path):
    made, checked, ran = talk(
        tmp_path, call(1, "new", folder="mi juego"), call(2, "doctor", folder="mi juego"),
        call(3, "run", folder="mi juego", frames=5, seed=1),
    )
    assert not made["result"]["isError"] and (tmp_path / "mi juego" / "AGENTS.md").is_file()
    assert not checked["result"]["isError"] and "Arranca y dibuja" in checked["result"]["content"][0]["text"]
    text, image = ran["result"]["content"]
    assert "Sin errores en 5 fotogramas" in text["text"] and image["mimeType"] == "image/png"
    assert pygame.image.load(io.BytesIO(base64.b64decode(image["data"]))).get_size() == (640, 480)


def test_a_broken_game_reports_its_line_and_never_breaks_the_protocol(tmp_path):
    (tmp_path / "main.py").write_text(
        'import pypex as px\nprint("ruido")\ndef draw():\n    px.graphics.prin("x", 0, 0)\npx.run("x", 100, 100)\n',
        encoding="utf-8",
    )
    ran, after = talk(tmp_path, call(1, "run", folder="."), {"id": 2, "method": "ping"})
    text = ran["result"]["content"][0]["text"]
    assert ran["result"]["isError"] and "main.py" in text and "ruido" in text and after["id"] == 2


def test_the_agent_plays_with_keys(tmp_path):
    (tmp_path / "main.py").write_text(
        'import pypex as px\ndef keypressed(key):\n    print("pulsa", key)\npx.run("x", 100, 100)\n', encoding="utf-8",
    )
    text, failed = answer(tmp_path, "run", folder=".", frames=3, keys=["space@2", "--version@1"])
    assert failed and "--press" in text  # «--version» llega como tecla, no como opción
    text, failed = answer(tmp_path, "run", folder=".", frames=3, keys=["space@2", "left@1+5"])
    assert not failed and text.splitlines() == ["pulsa left", "pulsa space"]


def test_the_agent_cannot_leave_its_folder(tmp_path):
    root = tmp_path / "juegos"
    root.mkdir()
    (root / "atajo").symlink_to(tmp_path, target_is_directory=True) if sys.platform != "win32" else None
    for folder in ("..", "../juegos-2", str(tmp_path), "atajo/otro"):
        if folder.startswith("atajo") and sys.platform == "win32":
            continue
        text, failed = answer(root, "new", folder=folder)
        assert failed and "fuera de" in text
    assert [p.name for p in tmp_path.iterdir()] == ["juegos"]


@pytest.mark.parametrize("arguments", [
    {}, {"folder": 3}, {"folder": ".", "frames": 0}, {"folder": ".", "frames": "9"}, {"folder": ".", "frames": True},
    {"folder": ".", "seed": 1.5}, {"folder": ".", "teclas": "a"}, {"folder": ".", "keys": "space@1"},
    {"folder": ".", "keys": [3]}, {"folder": ".", "keys": ["a@1"] * (_mcp.MAX_KEYS + 1)},
])
def test_bad_arguments_are_explained(tmp_path, arguments):
    text, failed = answer(tmp_path, "run", **arguments)
    assert failed and text.startswith("PyPex: ")


def test_api_comes_from_the_installed_engine(tmp_path):
    everything, _ = answer(tmp_path, "api")
    for module in pypex.__all__:
        assert f"px.{module}" in everything
    text, _ = answer(tmp_path, "api", query="px.graphics.print")
    assert text.startswith("px.graphics.print(")
    assert "px.physics.World.raycast(" in answer(tmp_path, "api", query="raycast")[0]  # objeto devuelto
    assert "keypressed(key)" in answer(tmp_path, "api", query="keypressed")[0]
    assert "kind: str = 'static'" in answer(tmp_path, "api", query="new_source")[0]
    assert "Nada en PyPex" in answer(tmp_path, "api", query="drawImageBonito")[0]
