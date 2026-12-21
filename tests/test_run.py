# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Bucle principal: px.run, callbacks y cierre."""

from types import SimpleNamespace

import pygame
import pytest

import pypex as px
from pypex import graphics
from pypex.core import MAX_DT, clamp_dt

from .conftest import key


def test_callbacks_run_in_love_order(frames):
    calls = []
    frames([[key("a")], [key("a", down=False)]])
    px.run(
        game={
            "load": lambda: calls.append("load"),
            "keypressed": lambda k: calls.append(f"keypressed {k}"),
            "keyreleased": lambda k: calls.append(f"keyreleased {k}"),
            "update": lambda dt: calls.append("update"),
            "draw": lambda: calls.append("draw"),
        }
    )
    assert calls == [
        "load",
        "keypressed a", "update", "draw",
        "keyreleased a", "update", "draw",
        "update", "draw",
    ]
    assert pygame.get_init() is False


def test_every_callback_is_optional(frames):
    frames([[]])
    px.run(game={})


def test_finds_functions_in_the_calling_file(frames, tmp_path):
    """Sin ``game=``, run() usa las funciones y la carpeta del archivo que llama."""
    frames([[]])
    namespace = {"px": px, "__file__": str(tmp_path / "juego.py")}
    code = "seen = []\ndef update(dt):\n    seen.append(px.graphics.get_width())\npx.run('t', 32, 24)"
    exec(code, namespace)
    assert namespace["seen"] == [32, 32]


def test_game_can_be_an_object_with_methods(frames):
    class Juego:
        def __init__(self):
            self.frames = 0

        def update(self, dt):
            self.frames += 1

    juego = Juego()
    frames([[]])
    px.run(game=juego)
    assert juego.frames == 2


def test_quit_from_load_closes_without_frames(frames):
    frames([[]])
    calls = []
    px.run(game={"load": px.quit, "update": lambda dt: calls.append(dt)})
    assert calls == []


def test_closing_the_window_stops_before_update(frames):
    calls = []
    frames([[pygame.event.Event(pygame.QUIT)]])
    px.run(game={"update": lambda dt: calls.append(dt)})
    assert calls == []


def test_error_in_game_propagates_and_releases_pygame(frames):
    frames([[]])

    def update(dt):
        raise ZeroDivisionError("fallo del juego")

    with pytest.raises(ZeroDivisionError, match="fallo del juego"):
        px.run(game={"update": update})
    assert pygame.get_init() is False
    with pytest.raises(RuntimeError, match="load"):
        graphics.get_width()


def test_run_can_be_called_again_but_not_nested(frames):
    frames([[]])
    px.run(game={})
    frames([[]])

    def load():
        px.run(game={})

    with pytest.raises(RuntimeError, match="en marcha"):
        px.run(game={"load": load})


def test_screen_is_cleared_with_background_before_draw(frames):
    frames([[]])
    seen = []

    def load():
        graphics.set_background_color(0, 0, 1)

    def draw():
        seen.append(tuple(graphics.get_surface().get_at((0, 0)))[:3])
        graphics.rectangle("fill", 0, 0, 4, 4)

    px.run(game={"load": load, "draw": draw})
    assert seen == [(0, 0, 255), (0, 0, 255)]


def test_window_size_and_title_are_validated():
    with pytest.raises(ValueError, match="width"):
        px.run("x", 0, 10, game={})
    with pytest.raises(ValueError, match="title"):
        px.run("", 10, 10, game={})


def test_non_callable_callback_is_rejected():
    with pytest.raises(TypeError, match="update"):
        px.run(game={"update": 3})


def test_assets_load_relative_to_root(frames, tmp_path):
    image = pygame.Surface((3, 5))
    pygame.image.save(image, str(tmp_path / "nave.png"))
    loaded = []
    frames([])
    px.run(game={"load": lambda: loaded.append(graphics.new_sprite("nave.png"))}, root=tmp_path)
    assert (loaded[0].width, loaded[0].height) == (3, 5)


def test_assets_of_a_game_object_load_from_the_file_of_its_class(frames, tmp_path, monkeypatch):
    folder = tmp_path / "juego"
    folder.mkdir()
    pygame.image.save(pygame.Surface((3, 5)), str(folder / "nave.png"))
    (folder / "partida_poo.py").write_text(
        "import pypex as px\n"
        "class Partida:\n"
        "    def load(self):\n"
        "        self.nave = px.graphics.new_sprite('nave.png')\n"
    )
    monkeypatch.syspath_prepend(str(folder))
    monkeypatch.chdir(tmp_path)  # se lanza desde otra carpeta
    import partida_poo

    game = partida_poo.Partida()
    frames([])
    px.run(game=game)
    assert (game.nave.width, game.nave.height) == (3, 5)


def test_assets_of_a_simple_namespace_still_load_from_the_current_folder(
    frames, tmp_path, monkeypatch
):
    pygame.image.save(pygame.Surface((3, 5)), str(tmp_path / "nave.png"))
    monkeypatch.chdir(tmp_path)
    loaded = []
    frames([])
    px.run(game=SimpleNamespace(load=lambda: loaded.append(graphics.new_sprite("nave.png"))))
    assert loaded[0].width == 3


def test_clamp_dt_limits_long_pauses():
    assert clamp_dt(5.0) == MAX_DT
    assert clamp_dt(-1.0) == 0.0
    assert clamp_dt(0.016) == 0.016
