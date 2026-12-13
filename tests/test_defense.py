# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Fortín: reglas, caminos, torres, interfaz, mapas, escenas e integración.

Desde 0.5 el juego está organizado en escenas (P05-04): ``titulo``,
``partida``, ``pausa``, ``mapa_superado`` y ``resultado``, con lo compartido en
``estado``. Las reglas y las cifras no cambian respecto a 0.3.
"""

import math

import pygame
import pytest

import pypex as px
from pypex import scene, tilemap

from .conftest import DEFENSE as GAME
from .conftest import defense

main = defense("main")
estado = defense("estado")
partida = defense("partida")
pausa = defense("pausa")
titulo = defense("titulo")
resultado = defense("resultado")
mapa_superado = defense("mapa_superado")
datos = defense("datos")


# --- Ayudas ------------------------------------------------------------------------


def click(x, y, button=1):
    return [
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(x, y), button=button),
        pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(x, y), button=button),
    ]


def press(name):
    return [pygame.event.Event(pygame.KEYDOWN, key=getattr(pygame, f"K_{name}"))]


def center(col, row):
    return col * 32 + 16, row * 32 + 16


def run_with(frames, events):
    """Juega el juego real fotograma a fotograma; devuelve la escena de cada fotograma."""
    seen = []
    frames(events)
    px.run(game={**vars(main), "update": lambda dt: seen.append(px.scene.current())}, root=GAME)
    return seen


def inside_game(frames, scenario, map_number=1):
    """Ejecuta ``scenario()`` con el juego cargado y el mapa indicado empezado."""
    frames([])

    def load():
        main.load()
        estado.new_game()
        px.scene.switch(partida, map_number)
        scenario()
        px.quit()

    px.run(game={"load": load}, root=GAME)


def tick(dt):
    """Un ``update`` como lo haría el motor: solo para la escena de arriba."""
    scene._dispatch("update", (dt,))


def advance(seconds, dt=1 / 30, until=None):
    """Avanza el juego; con ``until``, se detiene al llegar a esa escena."""
    for _ in range(round(seconds / dt)):
        tick(dt)
        if px.scene.current() is until:
            return


def coverage(col, row, kind):
    """Casillas de camino que quedarían al alcance de una torre en (col, row)."""
    cx, cy = partida.cell_center(col, row)
    reach = datos.TOWERS[kind]["range"]
    return sum(1 for route in partida.routes for cell in route
               if math.dist(partida.cell_center(*cell), (cx, cy)) <= reach)


def bot_build():
    """Estrategia fija: dos ballestas por bombarda, donde cubran más camino."""
    while True:
        kinds = [tower["kind"] for tower in partida.towers.values()]
        kind = "bombarda" if kinds.count("ballesta") >= 2 * kinds.count("bombarda") + 2 else "ballesta"
        if partida.gold < datos.TOWERS[kind]["cost"]:
            return
        partida.choose(kind)
        free = [(coverage(c, r, kind), -r, -c) for r in range(13) for c in range(20)
                if partida.why_not(c, r) is None]
        if not free:
            return
        _, row, col = max(free)
        partida.place_tower(-col, -row)


def play_to_the_end(build, dt):
    partida.fast = True
    for _ in range(100_000):
        if px.scene.current() is partida and partida.phase == "build":
            if build:
                bot_build()
            partida.start_wave()
        tick(dt)
        if px.scene.current() is resultado:
            return
    raise AssertionError("la partida no terminó")


# --- Mapas ---------------------------------------------------------------------------


@pytest.mark.parametrize("path", sorted((GAME / "maps").glob("*.txt")), ids=lambda p: p.name)
def test_maps_follow_the_design(path):
    """Sección 4: 20×13, al menos una S, un C y camino de cada S al castillo."""
    level = tilemap.from_text(path.read_text())
    assert (level.width, level.height) == (20, 13)
    assert set(str(level)) <= set(".#~SC\n")
    castle = level.find("C")
    assert len(castle) == 1 and level.find("S")
    for exit_ in level.find("S"):
        assert level.find_path(exit_, castle[0], solid=datos.BLOCKED) is not None
    assert len(tilemap.from_text((GAME / "maps" / "2.txt").read_text()).find("S")) == 2


# --- Reglas --------------------------------------------------------------------------


def test_costs_sales_and_enemy_rewards(frames):
    def scenario():
        partida.place_tower(3, 3)
        assert partida.gold == 40
        partida.sell_tower(3, 3)
        assert partida.gold == 50 and partida.towers == {} and partida.level.get(3, 3) == "."
        partida.choose("bombarda")
        partida.place_tower(3, 3)
        assert partida.gold == 10
        partida.spawn_enemy("jabali")
        boar = partida.enemies[0]
        partida.hurt(boar, 19)
        assert boar in partida.enemies and partida.gold == 10
        partida.hurt(boar, 1)
        assert partida.enemies == [] and partida.gold == 25
        assert estado.score == 30 and estado.defeated == 1
        assert partida.floating[0]["text"] == "+15"

    inside_game(frames, scenario)


def test_castle_lives_and_end_of_wave(frames):
    def scenario():
        partida.start_wave()
        assert partida.phase == "wave" and len(partida.to_spawn) == 6
        advance(60)
        assert partida.phase == "build"
        assert partida.lives == 10 - 6           # seis caracoles sin torres
        assert partida.wave == 2 and partida.gold == 60 + 10

    inside_game(frames, scenario)


def test_two_exits_take_turns_and_tougher_enemies(frames):
    def scenario():
        partida.start_wave()
        tick(0.01)
        advance(1.2)
        first, second = partida.enemies
        exits = partida.level.find("S")
        assert partida.level.cell_at(first["x"], first["y"]) in [exits[0], first["path"][0]]
        assert math.dist((second["x"], second["y"]), partida.cell_center(*exits[1])) <= 32
        assert first["max_hp"] == 6 * 1.5

    inside_game(frames, scenario, map_number=2)


def test_next_map_victory_and_defeat(frames):
    def scenario():
        partida.wave, partida.lives, estado.score = 5, 7, 100
        partida.wave_over()
        assert px.scene.current() is mapa_superado and estado.score == 100 + 7 * 50
        advance(2.1)
        assert px.scene.current() is partida and estado.map_number == 2
        assert (partida.gold, partida.lives, partida.wave, partida.phase) == (60, 10, 1, "build")
        partida.wave = 5
        partida.wave_over()
        assert px.scene.current() is resultado and resultado.victory
        # Derrota: una oleada sin torres con el castillo casi destruido.
        px.scene.switch(partida, 1)
        partida.lives = 1
        partida.start_wave()
        advance(60, until=resultado)
        assert px.scene.current() is resultado and not resultado.victory and partida.lives == 0
        assert not resultado.buttons[0]["enabled"]()   # 1 s sin responder
        advance(1.1)
        assert resultado.buttons[0]["enabled"]()

    inside_game(frames, scenario)


def test_pause_freezes_and_restart_loses_the_attempt(frames):
    def scenario():
        estado.score = 40                         # puntos del mapa anterior
        px.scene.switch(partida, 1)
        partida.place_tower(3, 3)
        partida.start_wave()
        advance(2)
        estado.score += 10
        px.scene.push(pausa)
        where = [(e["x"], e["y"]) for e in partida.enemies]
        advance(2)
        assert [(e["x"], e["y"]) for e in partida.enemies] == where
        px.scene.pop()
        assert px.scene.current() is partida and partida.phase == "wave"
        px.scene.push(pausa)
        pausa.restart_map()
        assert px.scene.current() is partida and partida.phase == "build"
        assert partida.towers == {} and partida.enemies == []
        assert estado.score == 40 and partida.gold == 60

    inside_game(frames, scenario)


# --- Caminos -----------------------------------------------------------------------


def test_enemies_go_around_a_new_tower_without_turning_back(frames):
    def scenario():
        partida.start_wave()
        tick(0.01)
        enemy = partida.enemies[0]
        heading = enemy["path"][0]
        ahead = enemy["path"][6]
        partida.place_tower(*ahead)
        assert ahead in partida.towers
        assert enemy["path"][0] == heading        # sigue hacia la misma casilla
        assert ahead not in enemy["path"]
        for _ in range(3000):                     # y llega al castillo sin atascarse
            if enemy not in partida.enemies:
                break
            cell = partida.level.cell_at(enemy["x"], enemy["y"])
            assert partida.level.get(*cell) not in "#~T"
            tick(1 / 30)
        assert enemy not in partida.enemies and partida.lives < 10

    inside_game(frames, scenario)


def test_closing_the_path_or_an_occupied_cell_is_rejected(frames):
    def scenario():
        assert partida.why_not(18, 5) == "Bloquearía el camino."
        partida.place_tower(18, 5)
        assert partida.towers == {} and partida.message == "Bloquearía el camino." and partida.gold == 60
        partida.start_wave()
        tick(0.01)
        enemy = partida.enemies[0]
        assert partida.why_not(*enemy["path"][0]) == "Casilla ocupada."
        assert partida.why_not(0, 0) == "Solo se construye sobre la hierba."
        partida.place_tower(3, 3)
        assert partida.why_not(3, 3) == "Casilla ocupada."

    inside_game(frames, scenario)


def test_an_enemy_is_never_left_without_a_path(frames):
    """Una torre que encerrara a un enemigo, aunque las salidas sigan abiertas, se rechaza."""
    def scenario():
        partida.spawn_enemy("caracol")
        enemy = partida.enemies[0]
        enemy["x"], enemy["y"] = partida.cell_center(1, 11)
        enemy["path"] = partida.level.find_path((1, 11), partida.castle, solid=datos.BLOCKED)
        partida.gold = 1000
        # Rodea la esquina (1, 11): solo le queda la salida por (2, 11) o (1, 10).
        partida.place_tower(1, 10)
        assert (1, 10) in partida.towers
        assert partida.why_not(2, 11) == "Bloquearía el camino."
        assert partida.find_routes() is not None

    inside_game(frames, scenario)


def test_routes_are_always_the_same(frames):
    first = []

    def scenario():
        first.append(partida.find_routes())
        px.scene.switch(partida, 1)
        assert partida.find_routes() == first[0]

    inside_game(frames, scenario)


# --- Torres ---------------------------------------------------------------------------


def test_towers_pick_the_most_advanced_enemy_in_range(frames):
    def scenario():
        partida.spawn_enemy("caracol")
        ahead = partida.enemies[0]
        partida.update_enemies(1.0)                 # el primero avanza 40 px
        partida.spawn_enemy("caracol")              # el segundo sale ahora: va detrás
        behind = partida.enemies[1]
        assert partida.distance_left(ahead) < partida.distance_left(behind)
        x, y = partida.cell_center(2, 4)
        assert partida.pick_target(x, y, 96) is ahead
        assert partida.pick_target(*partida.cell_center(18, 1), 96) is None   # nadie al alcance

    inside_game(frames, scenario)


def test_bombarda_hurts_everyone_in_its_blast(frames):
    def scenario():
        for _ in range(3):
            partida.spawn_enemy("jabali")
        near, close, far = partida.enemies
        near["x"], near["y"] = 100, 100
        close["x"], close["y"] = 130, 100
        far["x"], far["y"] = 145, 100
        partida.explode(100, 100)
        assert (near["hp"], close["hp"], far["hp"]) == (17, 17, 20)
        assert partida.effects["boom"].count() == 30

    inside_game(frames, scenario)


def test_bolt_follows_and_vanishes_if_its_enemy_dies(frames):
    def scenario():
        partida.place_tower(2, 4)
        partida.start_wave()
        for _ in range(300):
            tick(1 / 60)
            if partida.shots:
                break
        bolt = partida.shots[0]
        assert bolt["kind"] == "bolt" and bolt["target"] in partida.enemies
        partida.hurt(bolt["target"], 100)
        partida.update_shots(1 / 60)
        assert bolt not in partida.shots

    inside_game(frames, scenario)


# --- Interfaz y escenas -----------------------------------------------------------


def test_title_button_starts_and_quit_button_quits(frames):
    seen = run_with(frames, [[], click(320, 282)])
    assert seen[0] is titulo and seen[-1] is partida
    run_with(frames, [click(320, 338)])  # «Salir»: run termina por px.quit()


def test_button_acts_only_when_released_inside(frames):
    away = [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(320, 282), button=1),
            pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(10, 10), button=1)]
    seen = run_with(frames, [away])
    assert seen[-1] is titulo


def test_mouse_places_and_sells(frames):
    run_with(frames, [click(320, 282), click(*center(3, 3)), click(*center(3, 3), button=3)])
    assert partida.towers == {} and partida.gold == 60 - 20 + 10
    assert partida.message.startswith("Ballesta vendida")


def test_tower_buttons_and_preview_reason(frames):
    events = [click(320, 282), click(*center(3, 3)), click(*center(4, 3)), click(*center(5, 3)),
              [pygame.event.Event(pygame.MOUSEMOTION, pos=center(18, 5), rel=(0, 0), buttons=(0, 0, 0))], []]
    run_with(frames, events)
    assert len(partida.towers) == 3 and partida.gold == 0
    assert not partida.panel_buttons[0]["enabled"]() and not partida.panel_buttons[1]["enabled"]()
    assert partida.message == "No hay oro suficiente."   # la vista previa explica el motivo


def test_keyboard_shortcuts(frames):
    seen = run_with(frames, [click(320, 282), press("2"), press("f"), press("SPACE"), press("ESCAPE")])
    assert partida.chosen == "bombarda" and partida.fast
    assert seen[-1] is pausa and partida.phase == "wave" and partida.covered


def test_pause_buttons_with_the_mouse(frames):
    seen = run_with(frames, [click(320, 282), press("ESCAPE"), click(320, 222)])
    assert seen[-1] is partida and not partida.covered      # «Continuar»
    seen = run_with(frames, [click(320, 282), press("ESCAPE"), click(320, 334)])
    assert seen[-1] is titulo                                 # «Volver al inicio»


# --- Integración ---------------------------------------------------------------------


@pytest.mark.parametrize("dt", [0.1, 1 / 30])
def test_bot_wins_both_maps(frames, dt):
    def scenario():
        play_to_the_end(build=True, dt=dt)
        assert resultado.victory and estado.map_number == 2
        total = sum(n for waves in datos.WAVES.values() for wave in waves for n, _ in wave)
        assert total - 10 <= estado.defeated <= total   # casi todos derrotados

    inside_game(frames, scenario)


def test_without_towers_the_castle_falls(frames):
    def scenario():
        play_to_the_end(build=False, dt=0.1)
        assert not resultado.victory and estado.map_number == 1 and estado.defeated == 0

    inside_game(frames, scenario)
