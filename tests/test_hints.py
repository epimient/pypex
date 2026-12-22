# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Mensajes de error accionables de px.run() y de los recursos (P04-04, D-037)."""

import sys

import pygame
import pytest

import pypex as px


def game_file(tmp_path, code, name="main.py"):
    """Ejecuta ``code`` como si fuera el main.py de un juego en ``tmp_path``."""
    path = tmp_path / name
    path.write_text(code, encoding="utf-8")
    namespace = {"__file__": str(path), "__name__": "juego"}
    exec(compile(code, str(path), "exec"), namespace)
    return namespace


# --- Nombres parecidos -------------------------------------------------------


@pytest.mark.parametrize(
    ("written", "wanted"),
    [
        ("updte(dt)", "update"),
        ("Draw()", "draw"),
        ("key_pressed(key)", "keypressed"),
        ("mouse_pressed(x, y, button)", "mousepressed"),
        ("lod()", "load"),
    ],
)
def test_a_misspelled_function_gets_a_warning_and_the_game_goes_on(
    frames, tmp_path, capsys, written, wanted
):
    frames([[]])
    game_file(tmp_path, f"import pypex as px\ndef {written}:\n    pass\npx.run()\n")
    error = capsys.readouterr().err
    name = written.split("(")[0]
    assert "PyPex: aviso:" in error
    assert "main.py, línea 2" in error
    assert f"la función {name} se parece a {wanted}" in error


def test_no_warning_when_the_real_function_exists_or_names_are_far(frames, tmp_path, capsys):
    frames([[]])
    code = (
        "import pypex as px\n"
        "def update(dt): pass\n"
        "def updte(dt): pass\n"  # update existe: updte es otra función del juego
        "def update_towers(dt): pass\n"
        "def loader(): pass\n"
        "def drawing(): pass\n"
        "px.run()\n"
    )
    game_file(tmp_path, code)
    assert "aviso" not in capsys.readouterr().err


def test_games_and_examples_give_no_warnings(frames, capsys):
    """Ningún juego de referencia dispara un aviso falso."""
    from games.invaders import main as invaders
    from games.platformer import main as platformer

    from .conftest import DEFENSE, defense

    for game in (invaders, platformer):
        frames([[]])
        px.run(game=game)
    frames([[]])
    px.run(game=defense("main"), root=DEFENSE)   # con sus escenas
    assert "aviso" not in capsys.readouterr().err


# --- Parámetros --------------------------------------------------------------


@pytest.mark.parametrize(
    ("written", "expected"),
    [
        ("update()", "update debe recibir dt (escribe def update(dt):)"),
        ("load(dt)", "load debe definirse sin parámetros (escribe def load():)"),
        ("draw(dt)", "draw debe definirse sin parámetros"),
        ("keypressed()", "keypressed debe recibir key"),
        ("keyreleased(a, b)", "keyreleased debe recibir key"),
        ("mousepressed(x, y)", "mousepressed debe recibir x, y, button"),
        ("mousereleased(button)", "mousereleased debe recibir x, y, button"),
    ],
)
def test_wrong_parameters_fail_before_the_window_opens(tmp_path, written, expected):
    code = f"import pypex as px\n\n\ndef {written}:\n    pass\n\npx.run()\n"
    with pytest.raises(TypeError) as caught:
        game_file(tmp_path, code)
    message = str(caught.value)
    assert expected in message
    assert f"tu juego la define como {written}" in message
    assert "main.py, línea 4" in message
    assert pygame.display.get_init() is False


def test_flexible_parameters_are_accepted(frames):
    frames([[]])
    px.run(
        game={
            "update": lambda *args: None,
            "draw": lambda extra=1: None,
            "keypressed": lambda key, repeat=False: None,
        }
    )


# --- Rutas -------------------------------------------------------------------


def test_missing_sprite_suggests_a_similar_file(canvas, tmp_path):
    (tmp_path / "assets").mkdir()
    pygame.image.save(pygame.Surface((4, 4)), str(tmp_path / "assets" / "grass.png"))
    with pytest.raises(FileNotFoundError, match=r"¿Quisiste decir 'assets/grass.png'\?"):
        px.graphics.new_sprite("assets/gras.png")
    with pytest.raises(FileNotFoundError, match=r"¿Quisiste decir 'assets/grass.png'\?"):
        px.graphics.new_sprite("asets/grass.png")  # carpeta mal escrita


def test_missing_file_without_anything_similar_has_no_suggestion(canvas, tmp_path):
    (tmp_path / "notas.txt").write_text("hola")
    with pytest.raises(FileNotFoundError) as caught:
        px.graphics.new_sprite("assets/nave_espacial.png")
    assert "Quisiste" not in str(caught.value)


def test_missing_map_and_sound_suggest_too(frames, tmp_path):
    (tmp_path / "maps").mkdir()
    (tmp_path / "maps" / "1.txt").write_text("..\n..\n")
    (tmp_path / "sounds").mkdir()
    (tmp_path / "sounds" / "jump.wav").write_bytes(b"")
    errors = []

    def load():
        for attempt in (
            lambda: px.tilemap.load("maps/l.txt"),
            lambda: px.audio.new_source("sounds/jumpp.wav"),
        ):
            try:
                attempt()
            except FileNotFoundError as error:
                errors.append(str(error))

    frames([[]])
    px.run(game={"load": load}, root=tmp_path)
    assert "¿Quisiste decir 'maps/1.txt'?" in errors[0]
    assert "¿Quisiste decir 'sounds/jump.wav'?" in errors[1]


# --- Dónde está el error -----------------------------------------------------


@pytest.mark.skipif(sys.version_info < (3, 11), reason="add_note llega en Python 3.11")
def test_an_engine_error_points_to_the_line_of_the_game(frames, tmp_path):
    code = (
        "import pypex as px\n"
        "def load():\n"
        "    px.graphics.new_sprite('assets/falta.png')\n"
        "px.run()\n"
    )
    frames([[]])
    with pytest.raises(FileNotFoundError) as caught:
        game_file(tmp_path, code)
    notes = caught.value.__notes__
    assert len(notes) == 1
    assert "En tu juego: " in notes[0]
    assert "main.py, línea 3, en load()" in notes[0]
    assert "px.graphics.new_sprite('assets/falta.png')" in notes[0]


@pytest.mark.skipif(sys.version_info < (3, 11), reason="add_note llega en Python 3.11")
def test_an_error_in_the_game_itself_is_left_as_python_shows_it(frames, tmp_path):
    code = "import pypex as px\ndef update(dt):\n    1 / 0\npx.run()\n"
    frames([[]])
    with pytest.raises(ZeroDivisionError) as caught:
        game_file(tmp_path, code)
    assert not getattr(caught.value, "__notes__", [])
    assert pygame.get_init() is False  # el motor se cerró igualmente


@pytest.mark.skipif(sys.version_info < (3, 11), reason="add_note llega con Python 3.11")
def test_a_typo_on_a_pypex_object_lists_what_it_has(tmp_path):
    from pypex import _hints

    world, level = px.physics.new_world(0, 9), px.tilemap.from_text("..", 8)
    for call, expected in (
        (lambda: world.new_body(1, 2), "new_body es una función: px.physics.new_body(world, …)"),
        (lambda: level.get_cell(0, 0), "Un TileMap de PyPex tiene: cell_at, cell_rect"),
    ):
        with pytest.raises(AttributeError) as caught:
            call()
        _hints.annotate(caught.value, tmp_path)
        assert expected in "\n".join(caught.value.__notes__)
    assert "tile_size" in _hints.members_notice(caught.value)
    with pytest.raises(AttributeError) as caught:
        "texto".nada  # noqa: B018 - un objeto que no es de PyPex no recibe pista
    assert _hints.members_notice(caught.value) == ""
