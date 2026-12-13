"""Fortín (P03-08): reglas, caminos, torres, interfaz, mapas e integración."""

import math
from pathlib import Path

import pygame
import pytest

import pypex as px
from games.defense import main as fortin
from pypex import tilemap

GAME = Path(__file__).resolve().parents[1] / "games" / "defense"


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
    """Juega el juego real fotograma a fotograma con los eventos dados."""
    frames(events)
    px.run(game=fortin)
    return fortin


def inside_game(frames, scenario, map_number=1):
    """Ejecuta ``scenario()`` con el juego cargado y el mapa indicado empezado."""
    frames([])

    def load():
        fortin.load()
        fortin.new_game()
        if map_number != 1:
            fortin.start_map(map_number)
        scenario()
        px.quit()

    px.run(game={**vars(fortin), "load": load}, root=GAME)


def advance(seconds, dt=1 / 30, until=None):
    """Avanza el juego; con ``until``, se detiene al llegar a ese estado."""
    for _ in range(round(seconds / dt)):
        fortin.update(dt)
        if fortin.state == until:
            return


def coverage(col, row, kind):
    """Casillas de camino que quedarían al alcance de una torre en (col, row)."""
    cx, cy = fortin.cell_center(col, row)
    reach = fortin.TOWERS[kind]["range"]
    return sum(1 for route in fortin.routes for cell in route
               if math.dist(fortin.cell_center(*cell), (cx, cy)) <= reach)


def bot_build():
    """Estrategia fija: dos ballestas por bombarda, donde cubran más camino."""
    while True:
        kinds = [tower["kind"] for tower in fortin.towers.values()]
        kind = "bombarda" if kinds.count("ballesta") >= 2 * kinds.count("bombarda") + 2 else "ballesta"
        if fortin.gold < fortin.TOWERS[kind]["cost"]:
            return
        fortin.choose(kind)
        free = [(coverage(c, r, kind), -r, -c) for r in range(13) for c in range(20) if fortin.why_not(c, r) is None]
        if not free:
            return
        _, row, col = max(free)
        fortin.place_tower(-col, -row)


def play_to_the_end(build, dt):
    fortin.fast = True
    for _ in range(100_000):
        if fortin.state == "build":
            if build:
                bot_build()
            fortin.start_wave()
        fortin.update(dt)
        if fortin.state == "result":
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
        assert level.find_path(exit_, castle[0], solid=fortin.BLOCKED) is not None
    assert len(tilemap.from_text((GAME / "maps" / "2.txt").read_text()).find("S")) == 2


# --- Reglas --------------------------------------------------------------------------


def test_costs_sales_and_enemy_rewards(frames):
    def scenario():
        fortin.place_tower(3, 3)
        assert fortin.gold == 40
        fortin.sell_tower(3, 3)
        assert fortin.gold == 50 and fortin.towers == {} and fortin.level.get(3, 3) == "."
        fortin.choose("bombarda")
        fortin.place_tower(3, 3)
        assert fortin.gold == 10
        fortin.spawn_enemy("jabali")
        boar = fortin.enemies[0]
        fortin.hurt(boar, 19)
        assert boar in fortin.enemies and fortin.gold == 10
        fortin.hurt(boar, 1)
        assert fortin.enemies == [] and fortin.gold == 25
        assert fortin.score == 30 and fortin.defeated == 1
        assert fortin.floating[0]["text"] == "+15"

    inside_game(frames, scenario)


def test_castle_lives_and_end_of_wave(frames):
    def scenario():
        fortin.start_wave()
        assert fortin.state == "wave" and len(fortin.to_spawn) == 6
        advance(60)
        assert fortin.state == "build"
        assert fortin.lives == 10 - 6           # seis caracoles sin torres
        assert fortin.wave == 2 and fortin.gold == 60 + 10

    inside_game(frames, scenario)


def test_two_exits_take_turns_and_tougher_enemies(frames):
    def scenario():
        fortin.start_wave()
        fortin.update(0.01)
        advance(1.2)
        first, second = fortin.enemies
        exits = fortin.level.find("S")
        assert fortin.level.cell_at(first["x"], first["y"]) in [exits[0], first["path"][0]]
        assert math.dist((second["x"], second["y"]), fortin.cell_center(*exits[1])) <= 32
        assert first["max_hp"] == 6 * 1.5

    inside_game(frames, scenario, map_number=2)


def test_next_map_victory_and_defeat(frames):
    def scenario():
        fortin.wave, fortin.lives, fortin.score = 5, 7, 100
        fortin.wave_over()
        assert fortin.state == "map_done" and fortin.score == 100 + 7 * 50
        advance(2.1)
        assert fortin.state == "build" and fortin.map_number == 2
        assert (fortin.gold, fortin.lives, fortin.wave) == (60, 10, 1)
        fortin.wave = 5
        fortin.wave_over()
        assert fortin.state == "result" and fortin.won
        # Derrota: una oleada sin torres con el castillo casi destruido.
        fortin.start_map(1)
        fortin.lives = 1
        fortin.start_wave()
        advance(60, until="result")
        assert fortin.state == "result" and not fortin.won and fortin.lives == 0
        assert not fortin.result_buttons[0]["enabled"]()   # 1 s sin responder
        advance(1.1)
        assert fortin.result_buttons[0]["enabled"]()

    inside_game(frames, scenario)


def test_pause_freezes_and_restart_loses_the_attempt(frames):
    def scenario():
        fortin.score = 40                         # puntos del mapa anterior
        fortin.start_map(1)
        fortin.place_tower(3, 3)
        fortin.start_wave()
        advance(2)
        fortin.score += 10
        fortin.pause()
        where = [(e["x"], e["y"]) for e in fortin.enemies]
        advance(2)
        assert [(e["x"], e["y"]) for e in fortin.enemies] == where
        fortin.resume()
        assert fortin.state == "wave"
        fortin.pause()
        fortin.restart_map()
        assert fortin.state == "build" and fortin.towers == {} and fortin.enemies == []
        assert fortin.score == 40 and fortin.gold == 60

    inside_game(frames, scenario)


# --- Caminos -----------------------------------------------------------------------


def test_enemies_go_around_a_new_tower_without_turning_back(frames):
    def scenario():
        fortin.start_wave()
        fortin.update(0.01)
        enemy = fortin.enemies[0]
        heading = enemy["path"][0]
        ahead = enemy["path"][6]
        fortin.place_tower(*ahead)
        assert ahead in fortin.towers
        assert enemy["path"][0] == heading        # sigue hacia la misma casilla
        assert ahead not in enemy["path"]
        for _ in range(3000):                     # y llega al castillo sin atascarse
            if enemy not in fortin.enemies:
                break
            cell = fortin.level.cell_at(enemy["x"], enemy["y"])
            assert fortin.level.get(*cell) not in "#~T"
            fortin.update(1 / 30)
        assert enemy not in fortin.enemies and fortin.lives < 10

    inside_game(frames, scenario)


def test_closing_the_path_or_an_occupied_cell_is_rejected(frames):
    def scenario():
        assert fortin.why_not(18, 5) == "Bloquearía el camino."
        fortin.place_tower(18, 5)
        assert fortin.towers == {} and fortin.message == "Bloquearía el camino." and fortin.gold == 60
        fortin.start_wave()
        fortin.update(0.01)
        enemy = fortin.enemies[0]
        assert fortin.why_not(*enemy["path"][0]) == "Casilla ocupada."
        assert fortin.why_not(0, 0) == "Solo se construye sobre la hierba."
        fortin.place_tower(3, 3)
        assert fortin.why_not(3, 3) == "Casilla ocupada."

    inside_game(frames, scenario)


def test_an_enemy_is_never_left_without_a_path(frames):
    """Una torre que encerrara a un enemigo, aunque las salidas sigan abiertas, se rechaza."""
    def scenario():
        fortin.spawn_enemy("caracol")
        enemy = fortin.enemies[0]
        enemy["x"], enemy["y"] = fortin.cell_center(1, 11)
        enemy["path"] = fortin.level.find_path((1, 11), fortin.castle, solid=fortin.BLOCKED)
        fortin.gold = 1000
        # Rodea la esquina (1, 11): solo le queda la salida por (2, 11) o (1, 10).
        fortin.place_tower(1, 10)
        assert (1, 10) in fortin.towers
        assert fortin.why_not(2, 11) == "Bloquearía el camino."
        assert fortin.find_routes() is not None

    inside_game(frames, scenario)


def test_routes_are_always_the_same(frames):
    first = []

    def scenario():
        first.append(fortin.find_routes())
        fortin.start_map(1)
        assert fortin.find_routes() == first[0]

    inside_game(frames, scenario)


# --- Torres ---------------------------------------------------------------------------


def test_towers_pick_the_most_advanced_enemy_in_range(frames):
    def scenario():
        fortin.spawn_enemy("caracol")
        ahead = fortin.enemies[0]
        fortin.update_enemies(1.0)                 # el primero avanza 40 px
        fortin.spawn_enemy("caracol")              # el segundo sale ahora: va detrás
        behind = fortin.enemies[1]
        assert fortin.distance_left(ahead) < fortin.distance_left(behind)
        x, y = fortin.cell_center(2, 4)
        assert fortin.pick_target(x, y, 96) is ahead
        assert fortin.pick_target(*fortin.cell_center(18, 1), 96) is None   # nadie al alcance

    inside_game(frames, scenario)


def test_bombarda_hurts_everyone_in_its_blast(frames):
    def scenario():
        for _ in range(3):
            fortin.spawn_enemy("jabali")
        near, close, far = fortin.enemies
        near["x"], near["y"] = 100, 100
        close["x"], close["y"] = 130, 100
        far["x"], far["y"] = 145, 100
        fortin.explode(100, 100)
        assert (near["hp"], close["hp"], far["hp"]) == (17, 17, 20)
        assert fortin.effects["boom"].count() == 30

    inside_game(frames, scenario)


def test_bolt_follows_and_vanishes_if_its_enemy_dies(frames):
    def scenario():
        fortin.place_tower(2, 4)
        fortin.start_wave()
        for _ in range(300):
            fortin.update(1 / 60)
            if fortin.shots:
                break
        bolt = fortin.shots[0]
        assert bolt["kind"] == "bolt" and bolt["target"] in fortin.enemies
        fortin.hurt(bolt["target"], 100)
        fortin.update_shots(1 / 60)
        assert bolt not in fortin.shots

    inside_game(frames, scenario)


# --- Interfaz --------------------------------------------------------------------------


def test_title_button_starts_and_quit_button_quits(frames):
    game = run_with(frames, [click(320, 282)])
    assert game.state == "build"
    run_with(frames, [click(320, 338)])  # «Salir»: run termina por px.quit()


def test_button_acts_only_when_released_inside(frames):
    away = [pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(320, 282), button=1),
            pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(10, 10), button=1)]
    game = run_with(frames, [away])
    assert game.state == "title"


def test_mouse_places_and_sells(frames):
    game = run_with(frames, [click(320, 282), click(*center(3, 3)), click(*center(3, 3), button=3)])
    assert game.towers == {} and game.gold == 60 - 20 + 10
    assert game.message.startswith("Ballesta vendida")


def test_tower_buttons_and_preview_reason(frames):
    events = [click(320, 282), click(*center(3, 3)), click(*center(4, 3)), click(*center(5, 3)),
              [pygame.event.Event(pygame.MOUSEMOTION, pos=center(18, 5), rel=(0, 0), buttons=(0, 0, 0))], []]
    game = run_with(frames, events)
    assert len(game.towers) == 3 and game.gold == 0
    assert not game.panel_buttons[0]["enabled"]() and not game.panel_buttons[1]["enabled"]()
    assert game.message == "No hay oro suficiente."   # la vista previa explica el motivo


def test_keyboard_shortcuts(frames):
    game = run_with(frames, [click(320, 282), press("2"), press("f"), press("SPACE"), press("ESCAPE")])
    assert game.chosen == "bombarda" and game.fast
    assert game.state == "pause" and game.paused_from == "wave"


def test_pause_buttons_with_the_mouse(frames):
    game = run_with(frames, [click(320, 282), press("ESCAPE"), click(320, 222)])
    assert game.state == "build"
    game = run_with(frames, [click(320, 282), press("ESCAPE"), click(320, 334)])
    assert game.state == "title"


# --- Integración ---------------------------------------------------------------------


@pytest.mark.parametrize("dt", [0.1, 1 / 30])
def test_bot_wins_both_maps(frames, dt):
    def scenario():
        play_to_the_end(build=True, dt=dt)
        assert fortin.won and fortin.map_number == 2
        total = sum(n for waves in fortin.WAVES.values() for wave in waves for n, _ in wave)
        assert total - 10 <= fortin.defeated <= total   # casi todos derrotados

    inside_game(frames, scenario)


def test_without_towers_the_castle_falls(frames):
    def scenario():
        play_to_the_end(build=False, dt=0.1)
        assert not fortin.won and fortin.map_number == 1 and fortin.defeated == 0

    inside_game(frames, scenario)
