# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Guardar partidas (``px.save``) y sistema (``px.system``), desde 0.7 (D-056)."""

from pathlib import Path

import pytest

import pypex as px
from pypex import core, save, system


def run_with(frames, load, title="Mi juego"):
    frames([[]])
    px.run(title, 40, 30, game={"load": load})


def test_write_then_read_survives_between_runs(frames, monkeypatch, tmp_path):
    monkeypatch.setenv("PYPEX_SAVE_DIR", str(tmp_path / "guardado"))
    run_with(frames, lambda: px.save.write("partida", {"nivel": 3, "nombre": "Ñandú", "vidas": [1, 2]}))
    seen = []
    run_with(frames, lambda: seen.append(px.save.read("partida")))
    assert seen == [{"nivel": 3, "nombre": "Ñandú", "vidas": [1, 2]}]
    assert sorted(p.name for p in (tmp_path / "guardado").iterdir()) == ["partida"]  # sin temporales


def test_read_exists_remove_and_folder(frames, monkeypatch, tmp_path):
    monkeypatch.setenv("PYPEX_SAVE_DIR", str(tmp_path))
    results = {}

    def load():
        results["antes"] = (px.save.read("record"), px.save.read("record", 0), px.save.exists("record"))
        px.save.write("record", 120)
        results["después"] = (px.save.read("record", 0), px.save.exists("record"))
        results["borrar"] = (px.save.remove("record"), px.save.remove("record"))
        results["carpeta"] = px.save.get_folder()

    run_with(frames, load)
    assert results["antes"] == (None, 0, False)
    assert results["después"] == (120, True)
    assert results["borrar"] == (True, False)
    assert results["carpeta"] == str(tmp_path)


def test_folder_is_named_after_the_game_in_the_user_data_folder(frames, monkeypatch, tmp_path):
    monkeypatch.delenv("PYPEX_SAVE_DIR", raising=False)
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path))
    monkeypatch.setattr(save.sys, "platform", "linux")
    folders = []
    run_with(frames, lambda: folders.append(px.save.get_folder()), title='Invasores: "2"?')
    assert folders == [str(tmp_path / "Invasores 2")]
    monkeypatch.setattr(save.sys, "platform", "win32")
    monkeypatch.setenv("APPDATA", str(tmp_path / "Roaming"))
    folders.clear()
    run_with(frames, lambda: folders.append(px.save.get_folder()))
    assert folders == [str(tmp_path / "Roaming" / "Mi juego")]


def test_headless_uses_a_temporary_folder_that_is_removed(frames, monkeypatch, tmp_path):
    monkeypatch.delenv("PYPEX_SAVE_DIR", raising=False)
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "real"))
    monkeypatch.setattr(core, "_options", core._Options(fixed_step=True))
    folders = []

    def load():
        px.save.write("partida", 1)
        folders.append(Path(px.save.get_folder()))

    run_with(frames, load)
    assert not str(folders[0]).startswith(str(tmp_path / "real"))
    assert not folders[0].exists()
    assert not (tmp_path / "real").exists()


def test_bad_names_data_and_damaged_files_explain_the_problem(frames, monkeypatch, tmp_path):
    monkeypatch.setenv("PYPEX_SAVE_DIR", str(tmp_path))
    (tmp_path / "rota").write_text("{no es json", encoding="utf-8")
    errors = []

    def attempt(function, *args):
        try:
            function(*args)
        except Exception as error:  # noqa: BLE001 - se comprueba el tipo abajo
            errors.append((type(error).__name__, str(error)))

    def load():
        for name in ("../fuera", "a/b", "", ".oculto", "c:d", "aux", "CON.json", "lpt1", "partida.", "partida "):
            attempt(px.save.write, name, 1)
        attempt(px.save.read, 5)
        attempt(px.save.write, "x", {1, 2})
        attempt(px.save.write, "x", float("nan"))
        attempt(px.save.read, "rota")

    run_with(frames, load)
    assert [kind for kind, _ in errors] == ["ValueError"] * 10 + ["TypeError", "TypeError", "TypeError", "ValueError"]
    assert "nombre simple" in errors[0][1] and "reservado de Windows" in errors[5][1]
    assert "JSON" in errors[11][1]
    assert "dañado" in errors[13][1] and "rota" in errors[13][1]
    assert not (tmp_path.parent / "fuera").exists()


def test_save_needs_the_game_running():
    with pytest.raises(RuntimeError, match="juego en marcha"):
        px.save.read("partida")


def test_system_os_and_urls(monkeypatch):
    assert px.system.get_os() in ("linux", "windows", "macos")
    for platform, name in (("win32", "windows"), ("darwin", "macos"), ("linux", "linux")):
        monkeypatch.setattr(system.sys, "platform", platform)
        assert px.system.get_os() == name
    opened = []
    monkeypatch.setattr(system.webbrowser, "open", lambda url: opened.append(url) or True)
    assert px.system.open_url("https://itch.io") is True
    assert opened == ["https://itch.io"]
    monkeypatch.setattr(core, "_options", core._Options(fixed_step=True))
    assert px.system.open_url("https://itch.io") is False  # sin pantalla no abre nada
    assert opened == ["https://itch.io"]
    for bad in ("file:///etc/passwd", "javascript:alert(1)", "itch.io"):
        with pytest.raises(ValueError, match="http"):
            px.system.open_url(bad)
    with pytest.raises(TypeError):
        px.system.open_url(None)


def test_public_names():
    assert {"save", "system"} <= set(px.__all__)
    assert px.save.__all__ == ["exists", "get_folder", "read", "remove", "write"]
    assert px.system.__all__ == ["get_clipboard_text", "get_os", "open_url", "set_clipboard_text"]  # portapapeles desde 0.10
