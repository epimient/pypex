# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""La pausa de los juegos de ejemplo: Escape nunca cierra una partida en marcha."""

import importlib
import sys
from pathlib import Path

import pytest

import pypex as px

from .conftest import DEFENSE, defense

GAMES = Path(__file__).resolve().parents[1] / "games"
# Juego -> (carpeta, su portada, qué cambia mientras se juega)
CASES = {
    "invaders": ("start", lambda g: g.enemies[0]["x"]),
    "platformer": ("title", lambda g: g.time),
    "demolition": ("start", lambda g: tuple(g.ball.position)),
    "pinball": ("title", lambda g: g.flies[0]["body"].get_position()),
    "motocross": ("title", lambda g: g.count),
}


@pytest.fixture(params=CASES)
def case(request, monkeypatch, tmp_path):
    name = request.param
    if name in ("demolition", "pinball", "motocross"):
        pytest.importorskip("pymunk")
    monkeypatch.setenv("PYPEX_SAVE_DIR", str(tmp_path))
    monkeypatch.syspath_prepend(str(GAMES / name))  # motocross importa sus propios módulos
    game = importlib.import_module(f"games.{name}.main")
    yield game, GAMES / name, *CASES[name]
    for module in ("moto", "circuitos"):
        sys.modules.pop(module, None)


def test_escape_and_start_pause_and_resume_every_game(frames, monkeypatch, case):
    game, root, title, measure = case
    quits = []

    def tick(times=5):
        for _ in range(times):
            game.update(1 / 60)
        px.graphics.clear()
        game.draw()  # cada pantalla se dibuja sin fallar
        return measure(game)

    def load():
        game.load()
        real_quit = px.quit
        monkeypatch.setattr(px, "quit", lambda: quits.append(game.state))
        game.keypressed("return")
        if hasattr(game, "launch"):  # Derribo: una piedra por el aire
            game.launch(-20, 100)
        if hasattr(game, "flies"):  # Luciérnaga: ya lanzada
            game.flies[0]["body"].set_velocity(0, -1000)
        for toggle in (lambda: game.keypressed("escape"), lambda: game.gamepadpressed(1, "start")):
            before = tick()
            toggle()
            paused = tick()
            assert paused == tick(30)  # quieto
            toggle()
            assert game.state != title and tick(30) != before
        game.keypressed("escape")
        game.keypressed("space")  # Espacio y A también siguen
        paused = measure(game)
        assert tick(30) != paused
        game.keypressed("escape")
        game.keypressed("r")
        assert game.state != title
        game.keypressed("escape")
        game.gamepadpressed(1, "back")
        assert game.state == title and quits == []
        px.graphics.clear()
        game.draw()
        game.keypressed("escape")  # solo en la portada cierra el juego
        assert quits == [title]
        monkeypatch.undo()
        real_quit()

    frames([])
    game.state = title
    px.run(game={**vars(game), "load": load}, root=root)


def test_fortin_menus_work_with_the_keyboard(frames):
    interfaz, titulo, partida, pausa = (defense(name) for name in ("interfaz", "titulo", "partida", "pausa"))
    main = defense("main")

    def load():
        main.load()
        titulo.keypressed("return")
        assert px.scene.current() is partida
        partida.keypressed("escape")
        pausa.keypressed("up")  # la última: «Volver al inicio»
        assert interfaz.focus["label"] == "Volver al inicio"
        pausa.keypressed("down")
        assert interfaz.focus["label"] == "Continuar"
        pausa.draw()
        pausa.keypressed("return")
        assert px.scene.current() is partida
        interfaz.use_mouse()
        assert interfaz.focus is None  # el ratón vuelve a mandar
        px.quit()

    frames([])
    px.run(game={"load": load}, root=DEFENSE)
