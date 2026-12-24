# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Acciones de entrada, ``px.input`` (desde 0.13, D-079)."""

import pygame
import pytest

import pypex as px
from pypex import gamepad, input

from .conftest import key
from .test_gamepad_juegos import added, button, stick


@pytest.fixture(autouse=True)
def fake_devices(monkeypatch):
    monkeypatch.setattr(gamepad, "_open_device", lambda index: 100 + index)


def click(down, number=1):
    kind = pygame.MOUSEBUTTONDOWN if down else pygame.MOUSEBUTTONUP
    return pygame.event.Event(kind, pos=(5, 5), button=number)


def play(frames, events, load, **more):
    """Ejecuta un juego que crea sus acciones en load y apunta los avisos y el estado de cada fotograma."""
    seen = []

    def update(dt):
        seen.append(("estado", input.is_down("saltar"), round(input.get_axis("izquierda", "derecha"), 2)))

    frames(events, dt=1 / 60)
    px.run(game={"load": load, "update": update,
                 "actionpressed": lambda action: seen.append(("pulsa", action)),
                 "actionreleased": lambda action: seen.append(("suelta", action)), **more})
    return seen


def standard():
    input.bind("saltar", "space", "up", "mouse:1", "pad:a")
    input.bind("izquierda", "left", "pad:leftx-", "pad:dpleft")
    input.bind("derecha", "right", "pad:leftx+", "pad:dpright")


def test_any_control_of_an_action_presses_it_once(frames):
    seen = play(frames, [[key("space")], [key("up")], [key("space", down=False)], [key("up", down=False)],
                         [click(True)], [click(False)]], standard)
    assert seen == [
        ("pulsa", "saltar"), ("estado", True, 0),
        ("estado", True, 0),  # otra tecla de la misma acción: no avisa otra vez
        ("estado", True, 0),  # aún queda una pulsada
        ("suelta", "saltar"), ("estado", False, 0),
        ("pulsa", "saltar"), ("estado", True, 0),
        ("suelta", "saltar"), ("estado", False, 0),
        ("estado", False, 0),  # el fotograma del cierre
    ]


def test_a_key_alias_warns_even_in_one_frame(frames):
    """«enter» es «return»: pulsar y soltar en un fotograma avisa igual (auditoría A-9)."""
    seen = play(frames, [[key("return"), key("return", down=False)]],
                lambda: (standard(), input.bind("saltar", "enter")))
    assert seen[:3] == [("pulsa", "saltar"), ("suelta", "saltar"), ("estado", False, 0)]
    input.bind("saltar", "enter")
    assert input.get_bindings("saltar") == ["enter"]  # se enseña como lo escribió el juego
    input.clear()


def test_a_repeated_key_does_not_repeat_the_action(frames):
    """Con set_key_repeat llegan más KEYDOWN sin KEYUP: la acción avisa una vez."""
    seen = play(frames, [[key("space")], [key("space")], [key("space", down=False)]], standard)
    assert [event for event in seen if event[0] != "estado"] == [("pulsa", "saltar"), ("suelta", "saltar")]


def test_a_stick_is_gradual_and_counts_as_pressed_from_halfway(frames):
    seen = play(frames, [[added()], [stick("LEFTX", 12000)], [stick("LEFTX", 26000)], [stick("LEFTX", -32767)],
                         [button("DPAD_RIGHT")], [stick("LEFTX", 0)]], standard)
    axes = [entry for entry in seen if entry[0] != "estado" or entry[2] != 0]
    assert axes == [
        ("estado", False, 0.25),  # palanca a un tercio: gradual (desde la zona muerta), pero no pulsada
        ("pulsa", "derecha"), ("estado", False, 0.76),
        ("suelta", "derecha"), ("pulsa", "izquierda"), ("estado", False, -1.0),
        ("pulsa", "derecha"),  # cruceta a la derecha y palanca a la izquierda: el eje da 0 (no se apunta)
        ("suelta", "izquierda"), ("estado", False, 1.0),
        ("estado", False, 1.0),  # el fotograma del cierre
    ]


def test_pad_numbers_and_triggers(frames):
    def load():
        input.bind("disparar", "pad2:triggerright")
        input.bind("saltar", "pad1:b")
        input.bind("izquierda", "left")
        input.bind("derecha", "right")

    second = pygame.event.Event(pygame.CONTROLLERDEVICEADDED, device_index=1)
    trigger = pygame.event.Event(pygame.CONTROLLERAXISMOTION, instance_id=100, axis=pygame.CONTROLLER_AXIS_TRIGGERRIGHT,
                                 value=32767)
    trigger_two = pygame.event.Event(pygame.CONTROLLERAXISMOTION, instance_id=101,
                                     axis=pygame.CONTROLLER_AXIS_TRIGGERRIGHT, value=32767)
    seen = play(frames, [[added(), second], [trigger], [trigger_two], [button("B")]], load)
    # El gatillo del mando 1 (fotograma 2) no cuenta; el del 2 (fotograma 3), sí.
    assert seen[:5] == [("estado", False, 0), ("estado", False, 0), ("pulsa", "disparar"), ("estado", False, 0),
                        ("pulsa", "saltar")]


def test_scenes_hear_actions_too(frames):
    heard = []
    scene = {"actionpressed": lambda action: heard.append(action)}

    def load():
        standard()
        px.scene.switch(scene)

    play(frames, [[key("space")]], load)
    assert heard == ["saltar"]


def test_bindings_can_be_read_and_changed():
    input.clear()
    input.bind("saltar", "space", "pad:a")
    input.bind("saltar", "space", "W")  # repetido: no se duplica
    assert input.get_bindings("saltar") == ["space", "pad:a", "W"]
    input.unbind("saltar", "pad:a")
    assert input.get_bindings("saltar") == ["space", "W"]
    input.unbind("saltar")
    with pytest.raises(ValueError, match="desconocida"):
        input.get_bindings("saltar")
    input.clear()


def test_mistakes_explain_themselves():
    input.clear()
    input.bind("saltar", "space")
    for call, error, text in [
        (lambda: input.is_down("saltr"), ValueError, "Quisiste decir 'saltar'"),
        (lambda: input.is_down(3), TypeError, "texto"),
        (lambda: input.bind("", "space"), ValueError, "nombre"),
        (lambda: input.bind("x"), TypeError, "al menos un control"),
        (lambda: input.bind("x", 32), TypeError, "texto"),
        (lambda: input.bind("x", "espacio"), ValueError, "Tecla desconocida"),
        (lambda: input.bind("x", "mouse:9"), ValueError, "ratón"),
        (lambda: input.bind("x", "pad:z"), ValueError, "Botón de mando"),
        (lambda: input.bind("x", "pad:leftx"), ValueError, "sentido"),
        (lambda: input.bind("x", "pad:a+"), ValueError, "palancas"),
        (lambda: input.bind("x", "pad0:a"), ValueError, "desde 1"),
        (lambda: input.bind("x", "space", "nada"), ValueError, "Tecla desconocida"),
    ]:
        with pytest.raises(error, match=text):
            call()
    assert input.get_bindings("saltar") == ["space"]
    with pytest.raises(ValueError):
        input.get_bindings("x")  # el bind con un control malo no dejó nada a medias
    input.clear()


def test_each_run_starts_without_actions(frames):
    play(frames, [[]], standard)
    assert input._bindings == {} and input._held == set()


def test_the_public_names():
    assert "input" in px.__all__
    assert set(input.__all__) == {"bind", "clear", "get_axis", "get_bindings", "get_value", "is_down", "unbind"}
