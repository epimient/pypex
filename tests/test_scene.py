# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Escenas: px.scene.switch, push, pop y current (P05-03, D-039)."""

import types

import pygame
import pytest

import pypex as px

from .conftest import key


def recorder(name, log, **extra):
    """Escena como diccionario que apunta en ``log`` cada llamada."""
    def note(event):
        return lambda *args, **kwargs: log.append((name, event, *args, *kwargs.items()))

    scene = {event: note(event) for event in (
        "load", "enter", "leave", "pause", "resume", "update", "draw", "keypressed")}
    scene.update(extra)
    return scene


def test_switch_push_and_pop_call_each_function_in_order(frames):
    log = []
    a, b = recorder("a", log), recorder("b", log)

    def load():
        px.scene.switch(a, 1, mapa=2)
        px.scene.push(b)
        px.scene.pop()
        px.scene.push(b, "otra vez")
        px.scene.switch(a)
        px.quit()

    frames([])
    px.run(game={"load": load})
    assert log == [
        ("a", "load"), ("a", "enter", 1, ("mapa", 2)),
        ("a", "pause"), ("b", "load"), ("b", "enter"),
        ("b", "leave"), ("a", "resume"),
        ("a", "pause"), ("b", "enter", "otra vez"),          # load solo la primera vez
        ("b", "leave"), ("a", "leave"), ("a", "enter"),      # switch quita todas
    ]


def test_only_the_top_scene_updates_and_gets_input_but_all_draw(frames):
    log = []
    below, above = recorder("debajo", log), recorder("encima", log)

    def load():
        px.scene.switch(below)
        px.scene.push(above)
        log.clear()

    frames([[key("a")]])
    px.run(game={"load": load, "update": lambda dt: log.append(("juego", "update")),
                 "draw": lambda: log.append(("juego", "draw"))})
    first_frame = log[: log.index(("encima", "draw")) + 1]
    assert first_frame == [
        ("encima", "keypressed", "a"),
        ("juego", "update"), ("encima", "update", 0.016),
        ("juego", "draw"), ("debajo", "draw"), ("encima", "draw"),
    ]


def test_each_scene_draws_without_the_camera_of_the_one_below(frames):
    seen = []

    def draw_below():
        px.graphics.translate(-100, -50)

    def draw_above():
        px.graphics.set_color(1, 0, 0)
        px.graphics.rectangle("fill", 0, 0, 4, 4)
        seen.append(px.graphics.get_surface().get_at((1, 1)))

    def load():
        px.scene.switch({"draw": draw_below})
        px.scene.push({"draw": draw_above})

    frames([[]])
    px.run(game={"load": load}, width=20, height=20)
    assert seen[0] == (255, 0, 0, 255)


def test_switching_inside_a_callback_takes_effect_at_once(frames):
    log = []
    second = recorder("segunda", log)
    first = recorder("primera", log, keypressed=lambda key: px.scene.switch(second, key))

    frames([[key("a"), key("b")], []])
    px.run(game={"load": lambda: px.scene.switch(first)})
    assert ("segunda", "enter", "a") in log
    assert ("segunda", "keypressed", "b") in log   # la tecla siguiente ya va a la nueva
    assert px.scene.current() is None              # al terminar run, la pila se vacía


def test_a_scene_can_be_a_module_a_dict_or_an_object(frames):
    module = types.ModuleType("titulo")
    module.seen = []
    module.update = lambda dt: module.seen.append("módulo")

    class Partida:
        def __init__(self):
            self.seen = []

        def enter(self, mapa):
            self.seen.append(mapa)

        def update(self, dt):
            self.seen.append("objeto")

    partida = Partida()
    order = []

    def load():
        px.scene.switch(module)
        order.append(px.scene.current())

    def update(dt):
        if module.seen and px.scene.current() is module:
            px.scene.switch(partida, 3)
            order.append(px.scene.current())

    frames([[], [], []])
    px.run(game={"load": load, "update": update})
    assert order == [module, partida]
    assert module.seen == ["módulo"] and partida.seen[:2] == [3, "objeto"]


def test_mistakes_get_clear_messages(frames):
    errors = []

    class Pausa:
        def update(self, dt):
            pass

    def attempt(action):
        try:
            action()
        except (TypeError, RuntimeError) as error:
            errors.append(str(error))

    def load():
        attempt(lambda: px.scene.switch(Pausa))
        attempt(lambda: px.scene.switch("titulo"))
        attempt(lambda: px.scene.switch({"update": lambda: None}))
        attempt(lambda: px.scene.switch({"leave": lambda now: None}))
        px.scene.switch({})
        attempt(px.scene.pop)

    frames([])
    px.run(game={"load": load})
    assert "se recibió la clase Pausa. Pasa un objeto: Pausa()." in errors[0]
    assert "no str" in errors[1]
    assert "update debe recibir dt" in errors[2]
    assert "leave debe definirse sin parámetros" in errors[3]
    assert "pop() necesita una escena debajo" in errors[4]
    with pytest.raises(RuntimeError, match="solo funciona con el juego en marcha"):
        px.scene.switch({})


def test_a_misspelled_scene_function_gets_a_warning(frames, capsys):
    module = types.ModuleType("pausa")

    def resumen():
        pass

    def Resume():  # noqa: N802 - mayúscula a propósito
        pass

    def entra(x):
        pass

    module.resumen, module.Resume, module.entra = resumen, Resume, entra
    frames([])
    px.run(game={"load": lambda: px.scene.switch(module)})
    err = capsys.readouterr().err
    assert "la función Resume se parece a resume" in err
    # Nombres españoles corrientes no se confunden con enter, leave, pause o resume.
    assert "resumen" not in err and "entra" not in err


def test_without_scenes_nothing_changes(frames):
    calls = []
    frames([[]])
    px.run(game={"update": lambda dt: calls.append(px.scene.current())})
    assert calls == [None, None]
    assert pygame.get_init() is False


def test_every_new_scene_object_gets_its_load(frames):
    # Python reutiliza el id() de un objeto borrado: no sirve para recordar escenas.
    created, loaded = [], []

    class Screen:
        def __init__(self):
            created.append(1)

        def load(self):
            loaded.append(1)

        def update(self, dt):
            px.scene.switch(Screen())

    frames([[]] * 10)
    px.run(game={"load": lambda: px.scene.switch(Screen())})
    assert len(created) > 10
    assert len(loaded) == len(created)
