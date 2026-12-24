# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Guardianes del Reino Antiguo: las reglas de games/guardianes/DISENO.md (desde 0.15)."""

import importlib
import sys
from pathlib import Path

import pytest

import pygame

import pypex as px
from pypex import gamepad

from .conftest import key
from .test_gamepad_juegos import added, stick

GAME = Path(__file__).resolve().parents[1] / "games" / "guardianes"
MODULES = ["personajes", "combate", "jugadores", "escenas", "main"]


@pytest.fixture(scope="module")
def g():
    """Los módulos del juego, importados desde su carpeta como hace ``pypex run``."""
    saved = {name: sys.modules.pop(name) for name in MODULES if name in sys.modules}
    sys.path.insert(0, str(GAME))
    modules = {name: importlib.import_module(name) for name in MODULES}
    yield type("Juego", (), {k: v for m in modules.values() for k, v in vars(m).items()})
    for name in MODULES:
        sys.modules.pop(name, None)
    sys.modules.update(saved)
    sys.path.remove(str(GAME))


def nuevo(g):
    return g.Combate(g.Equipo("Luz", [g.Guerrera(), g.Mago(), g.Arquera()]),
                     g.Equipo("Sombra", [g.Guerrera(), g.Mago(), g.Arquera()]))


def jugar(g, combate, quien, tipo, objetivo=None):
    """Aplica una acción buscando a los personajes por nombre."""
    p = next(x for x in combate.activo.personajes if x.nombre == quien)
    o = next(x for x in combate.rival.personajes if x.nombre == objetivo) if objetivo else None
    return combate.aplicar(g.Accion(p, tipo, o))


def test_the_damage_table_of_the_design(g):
    tabla = {"Guerrera": [7, 24, 19], "Mago": [22, 22, 22], "Arquera": [5, 24, 16]}
    for atacante, daños in tabla.items():
        for objetivo, daño in zip(["Guerrera", "Mago", "Arquera"], daños):
            combate = nuevo(g)
            assert jugar(g, combate, atacante, "atacar", objetivo)[0].daño == daño, (atacante, objetivo)


def test_life_stays_between_zero_and_its_maximum(g):
    mago = g.Mago()
    mago.vida -= 500
    assert mago.vida == 0 and not mago.vivo
    mago.vida = 1000
    assert mago.vida == 70
    assert g.Guerrera().vida_max == 100
    arquera = g.Arquera()
    arquera.defensa -= 99
    assert arquera.defensa == 0


def test_a_generic_character_cannot_exist(g):
    with pytest.raises(TypeError):
        g.Personaje("Nadie", 50, 10, 10)

    class SinHabilidad(g.Personaje):
        pass

    with pytest.raises(TypeError):
        SinHabilidad("Nadie", 50, 10, 10)


def test_a_fourth_character_works_without_touching_combate(g):
    class Curandera(g.Personaje):
        HABILIDAD = "Curar"
        APUNTA = False

        def __init__(self):
            super().__init__("Curandera", 60, 10, 10)

        def habilidad(self, combate, objetivo):
            for aliado in combate.activo.vivos():
                aliado.vida += 20
            return []

    combate = g.Combate(g.Equipo("Luz", [Curandera(), g.Mago()]), g.Equipo("Sombra", [g.Guerrera()]))
    jugar(g, combate, "Curandera", "atacar", "Guerrera")
    assert combate.equipos[1].personajes[0].vida == 95  # el mínimo de 5


def test_defending_halves_the_damage_until_the_next_turn(g):
    combate = nuevo(g)
    jugar(g, combate, "Mago", "defender")
    assert jugar(g, combate, "Guerrera", "atacar", "Mago")[0].daño == 12
    assert not combate.rival.personajes[1].defendiendo  # Luz vuelve a jugar: se acabó


def test_the_same_character_cannot_act_twice_in_a_row(g):
    combate = nuevo(g)
    jugar(g, combate, "Mago", "atacar", "Guerrera")
    jugar(g, combate, "Mago", "atacar", "Guerrera")
    assert "Mago" not in [p.nombre for p in combate.pueden_actuar()]
    with pytest.raises(ValueError):
        jugar(g, combate, "Mago", "atacar", "Guerrera")
    for p in combate.activo.personajes[:2]:
        p.vida = 0
    assert [p.nombre for p in combate.pueden_actuar()] == ["Arquera"]  # la única que queda, aunque repita


def test_guard_forces_the_target_until_her_side_plays_again(g):
    combate = nuevo(g)
    jugar(g, combate, "Guerrera", "habilidad")
    assert [o.nombre for o in combate.objetivos()] == ["Guerrera"]
    with pytest.raises(ValueError):
        jugar(g, combate, "Arquera", "atacar", "Mago")
    jugar(g, combate, "Arquera", "atacar", "Guerrera")
    assert len(combate.objetivos()) == 3


def test_storm_hits_every_enemy_alive(g):
    combate = nuevo(g)
    combate.rival.personajes[2].vida = 0
    golpes = jugar(g, combate, "Mago", "habilidad")
    assert [(x.objetivo.nombre, x.daño) for x in golpes] == [("Guerrera", 11), ("Mago", 11)]


def test_sure_arrow_lowers_the_defense_for_the_rest_of_the_fight(g):
    combate = nuevo(g)
    golpes = jugar(g, combate, "Arquera", "habilidad", "Guerrera")
    assert golpes[0].daño == 5 and combate.activo.personajes[0].defensa == 12  # ya es el turno de Sombra


def test_a_skill_waits_two_turns_of_its_side(g):
    combate = nuevo(g)
    mago = combate.activo.personajes[1]

    def puede_tormenta():
        return any(a.tipo == "habilidad" and a.personaje is mago for a in combate.acciones_validas())

    jugar(g, combate, "Mago", "habilidad")
    assert mago.recarga == 2
    jugar(g, combate, "Guerrera", "defender")
    jugar(g, combate, "Guerrera", "defender")  # 1.er turno de Luz después de la Tormenta
    jugar(g, combate, "Arquera", "defender")
    assert not puede_tormenta()  # 2.º turno: el Mago ya no es el último, pero sigue recargando
    jugar(g, combate, "Arquera", "defender")
    jugar(g, combate, "Guerrera", "defender")
    assert puede_tormenta()


def test_the_fight_ends_when_a_side_has_nobody_standing(g):
    combate = nuevo(g)
    for p in combate.rival.personajes[1:]:
        p.vida = 0
    combate.rival.personajes[0].vida = 5
    golpes = jugar(g, combate, "Mago", "atacar", "Guerrera")
    assert golpes[0].derribado and combate.ganador.nombre == "Luz"
    assert combate.acciones_validas() == [] and combate.turno == 1


def test_a_person_chooses_with_the_menu(g):
    combate = nuevo(g)
    humano = g.Humano(combate.activo)
    humano.empezar_turno(combate)
    assert humano.tecla("escape") is False  # nada que deshacer: la escena abre la pausa
    for tecla in ["down", "return", "return"]:  # el Mago → Atacar
        humano.tecla(tecla)
    assert humano.paso == "objetivo" and [o.nombre for o in humano.opciones()] == ["Guerrera", "Mago", "Arquera"]
    humano.tecla("backspace")
    assert humano.paso == "accion"
    for tecla in ["down", "return"]:  # Tormenta, sin objetivo
        humano.tecla(tecla)
    assert humano.accion == g.Accion(combate.activo.personajes[1], "habilidad")
    assert humano.tecla("down") is False


def test_the_machine_finishes_off_and_storms(g):
    combate = nuevo(g)
    maquina = g.Maquina(combate.activo)
    combate.rival.personajes[2].vida = 10
    maquina.empezar_turno(combate)
    maquina.actualizar(0.3)
    assert maquina.accion is None  # todavía «piensa»
    maquina.actualizar(0.3)
    assert (maquina.accion.tipo, maquina.accion.personaje.nombre) == ("habilidad", "Mago")  # 11+11+10 y un derribo
    assert combate.rival.personajes[2].vida == 10  # puntuar no toca el combate de verdad


def test_two_machines_always_end_the_same_and_soon(g):
    def partida():
        combate = nuevo(g)
        jugadores = [g.Maquina(e) for e in combate.equipos]
        registro = []
        while not combate.ganador:
            assert combate.turno < 80
            j = jugadores[combate.equipos.index(combate.activo)]
            j.empezar_turno(combate)
            j.actualizar(1)
            registro.append(repr(j.accion))
            combate.aplicar(j.accion)
        return registro, combate.ganador.nombre

    assert partida() == partida()


# --- Las pantallas ------------------------------------------------------------------------


def test_from_the_title_the_keyboard_plays_a_turn(g, frames):
    seen = {}

    def load():
        g.cargar()
        px.scene.switch(g.Portada())

    def update(dt):
        escena = px.scene.current()
        seen.setdefault(type(escena).__name__, escena)

    # Enter: 1 jugador. Abajo y Enter: el Mago. Enter: Atacar. Enter: la Guerrera rival.
    teclas = ["return", "down", "return", "return", "return"]
    frames([[]] + [e for t in teclas for e in ([key(t)], [key(t, down=False)], [])] + [[]] * 20, dt=1 / 60)
    px.run(game={"load": load, "update": update}, root=GAME)
    combate = seen["EscenaCombate"]
    assert combate.modo == 1 and combate.registro.startswith("El Mago de Luz ataca a la Guerrera: −22")


def test_a_whole_fight_on_screen_reaches_the_result_and_escape_pauses(g, frames):
    seen = []

    def load():
        g.cargar()
        px.scene.switch(g.EscenaCombate(), 1)
        escena = px.scene.current()
        escena.jugadores[0] = g.Maquina(escena.combate.equipos[0])  # dos máquinas
        escena.empezar_turno()

    def update(dt):
        escena = px.scene.current()
        seen.append(type(escena).__name__)
        if isinstance(escena, g.Resultado):
            px.quit()

    eventos = [[], [key("escape")], [key("escape", down=False)], [], [key("escape")]] + [[]] * 8000
    frames(eventos, dt=1 / 30)
    px.run(game={"load": load, "update": update}, root=GAME)
    assert seen[3] == "Pausa" and seen[5] == "EscenaCombate"  # Esc pausa y Esc sigue
    assert seen[-1] == "Resultado"


def test_the_stick_moves_the_menus_like_the_dpad(g, frames, monkeypatch):
    """DISENO.md, 2.7: «cruceta o palanca». Abajo con la palanca y A: 2 jugadores."""
    monkeypatch.setattr(gamepad, "_open_device", lambda index: 100 + index)
    juego = sys.modules["main"]
    seen = {}

    def update(dt):
        seen.setdefault(type(px.scene.current()).__name__, px.scene.current())

    a = pygame.event.Event(pygame.CONTROLLERBUTTONDOWN, instance_id=100, button=pygame.CONTROLLER_BUTTON_A)
    frames([[added()], [stick("LEFTY", 32767)], [stick("LEFTY", 0)], [a], [], []], dt=1 / 60)
    px.run(game={"load": juego.load, "actionpressed": juego.actionpressed, "update": update}, root=GAME)
    assert seen["EscenaCombate"].modo == 2


def test_the_rematch_starts_with_the_side_that_lost(g, frames):
    seen = []

    def load():
        g.cargar()
        combate = nuevo(g)
        for p in combate.equipos[0].personajes:
            p.vida = 0  # ganó Sombra
        px.scene.switch(g.Resultado(), combate, 2, {p: 0 for e in combate.equipos for p in e.personajes})

    def update(dt):
        escena = px.scene.current()
        if isinstance(escena, g.EscenaCombate):
            seen.append((escena.combate.activo.nombre, escena.registro))
            px.quit()

    frames([[], [key("return")], [key("return", down=False)], []], dt=1 / 60)
    px.run(game={"load": load, "update": update}, root=GAME)
    assert seen == [("Luz", "¡Que empiece el combate! Juega Luz.")]

    def load_sombra():
        g.cargar()
        combate = nuevo(g)
        for p in combate.equipos[1].personajes:
            p.vida = 0  # ganó Luz: la revancha la empieza Sombra
        px.scene.switch(g.Resultado(), combate, 2, {p: 0 for e in combate.equipos for p in e.personajes})

    seen.clear()
    frames([[], [key("return")], [key("return", down=False)], []], dt=1 / 60)
    px.run(game={"load": load_sombra, "update": update}, root=GAME)
    assert seen == [("Sombra", "¡Que empiece el combate! Juega Sombra.")]
