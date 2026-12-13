# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Reglas de Brinco (sección 12 del diseño): puntos, vidas, niveles y pantallas."""

import pytest

import pypex as px
from games.platformer import main as brinco

from .conftest import key, playing

DT = 1 / 60


def start(frames, level=1, script=None):
    """Brinco en juego en un nivel; después se maneja llamando a sus funciones.

    Los niveles se cargan dentro de run(), como exige px.tilemap.load; un
    ``script`` que cambie de nivel se ejecuta también dentro.
    """

    def load():
        brinco.load()
        brinco.new_game()
        brinco.start_level(level)
        if script:
            script(brinco)

    frames([])
    px.run(game={**vars(brinco), "load": load})
    return brinco


@pytest.fixture
def game(frames):
    return start(frames)


def place(rect, x, bottom):
    rect.x, rect.y = x, bottom - rect.height


def steps(seconds, dt=DT):
    for _ in range(round(seconds / dt)):
        brinco.update(dt)


def test_starts_on_the_title_and_space_begins(frames):
    seen = []
    frames([[], [key("space")], []])
    px.run(game={**vars(brinco), "update": lambda dt: (seen.append(brinco.state), brinco.update(dt))})
    assert seen[0] == "title" and seen[-1] == "play"
    assert brinco.player["vy"] >= 0  # el Espacio que empieza no hace saltar


def test_coin_gives_points_and_disappears(game):
    coin = game.coins[0]
    count = len(game.coins)
    place(game.player["box"], coin.x - 3, coin.bottom + 4)
    game.check_touches()
    assert (game.score, game.coins_taken, len(game.coins)) == (10, 1, count - 1)


def test_stomping_an_enemy_kills_it_and_bounces(game):
    enemy = game.enemies[0]["box"]
    box = game.player["box"]
    place(box, enemy.x, enemy.y + 4)
    game.player["previous_bottom"] = enemy.y - 2
    game.player["vy"] = 200.0
    game.check_touches()
    assert game.enemies == [] and game.score == 50
    assert game.player["vy"] == -game.STOMP_BOUNCE and game.lives == 3


def test_touching_an_enemy_from_the_side_costs_a_life(game):
    enemy = game.enemies[0]["box"]
    place(game.player["box"], enemy.x - 10, enemy.bottom)
    game.player["previous_bottom"] = enemy.bottom
    game.check_touches()
    assert game.lives == 2 and len(game.enemies) == 1
    assert game.player["box"] == game.new_player()["box"]   # vuelve al inicio
    assert game.invulnerable == game.INVULNERABLE_TIME
    # Mientras parpadea, otro toque no quita vida.
    place(game.player["box"], enemy.x - 10, enemy.bottom)
    game.check_touches()
    assert game.lives == 2


def test_invulnerability_runs_out(game):
    game.invulnerable = game.INVULNERABLE_TIME
    steps(1.05)
    assert game.invulnerable == 0


def test_spikes_cost_a_life(frames):
    start(frames, level=3)
    spike = brinco.spikes[0]
    place(brinco.player["box"], spike.x + 4, spike.bottom)
    brinco.check_touches()
    assert brinco.lives == 2


def test_falling_off_the_level_costs_a_life(game):
    game.player["box"].y = game.level.pixel_height + 1
    game.check_touches()
    assert game.lives == 2


def test_losing_every_life_is_a_defeat_and_waits_before_restart(frames):
    start(frames, script=defeat_and_restart)


def defeat_and_restart(game):
    for _ in range(3):
        game.invulnerable = 0
        game.lose_life()
    assert (game.state, game.won) == ("result", False)
    game.keypressed("space")
    assert game.state == "result"  # aún no ha pasado RESULT_DELAY
    steps(1.0)
    game.keypressed("return")
    assert game.state == "title" and game.lives == 3 and game.score == 0


def test_flag_finishes_the_level_with_bonus_and_loads_the_next(frames):
    start(frames, script=finish_level_one)


def finish_level_one(game):
    place(game.player["box"], game.flag.x, game.flag.bottom)
    game.check_touches()
    assert game.state == "level_done" and game.score == 100 + 20 * 3
    steps(1.4)
    assert game.state == "level_done"   # el aviso dura 1,5 s
    steps(0.2)
    assert (game.state, game.level_number) == ("play", 2)


def test_last_flag_is_a_victory(frames):
    game = start(frames, level=3)
    place(game.player["box"], game.flag.x, game.flag.bottom)
    game.check_touches()
    steps(1.6)
    assert (game.state, game.won) == ("result", True)


def test_enemies_turn_at_walls_and_edges_and_never_fall(frames):
    game = start(frames, level=2)
    for _ in range(round(30 / DT)):
        game.move_enemies(DT)
        for enemy in game.enemies:
            box = enemy["box"]
            col, row = game.level.cell_at(box.x + box.width / 2, box.bottom + 1)
            assert game.level.get(col, row) in game.SOLID, "un enemigo quedó sin suelo"
    directions = {enemy["dir"] for enemy in game.enemies}
    assert directions <= {-1, 1}


def test_dirt_is_solid_too(frames):
    """Regresión: la tierra ("d") no era sólida y se atravesaban paredes."""
    game = start(frames, level=2)
    wall = game.level.cell_rect(51, 12)
    assert game.level.get(51, 12) == "d"
    box = game.player["box"]
    place(box, wall.x - 40, wall.bottom)
    for _ in range(20):
        game.level.move(box, 16, 0, solid=game.SOLID)
    assert box.right == wall.x


def run_bot(frames, dt):
    """Corre a la derecha y salta ante huecos, paredes y pinchos.

    Sin enemigos, para comprobar que el terreno de los tres niveles se puede
    completar con cualquier dt; los pinchos y las caídas siguen quitando vidas.
    """
    trace = []

    def update(step):
        if brinco.state == "play":
            brinco.enemies = []
            box = brinco.player["box"]
            col, row = int((box.right + 6) // 32), int(box.bottom // 32)
            gap = all(brinco.level.get(c, row) not in brinco.SOLID for c in (col, col + 1))
            wall = any(brinco.level.get(c, row - 1) in brinco.SOLID for c in (col, col + 1))
            spike = any(s.overlaps(px.Rect(box.right, box.y, 22, box.height)) for s in brinco.spikes)
            if brinco.player["on_ground"] and (gap or wall or spike):
                brinco.keypressed("space")
        brinco.update(step)
        trace.append((brinco.state, brinco.level_number, brinco.lives))
        if brinco.state == "result":
            px.quit()

    frames([[key("right")], *[[]] * round(60 / dt)], dt=dt)
    px.run(game=playing(brinco, update=update))
    return trace


@pytest.mark.parametrize("dt", [1 / 60, 0.1])
def test_bot_completes_the_three_levels_without_losing_lives(frames, dt):
    trace = run_bot(frames, dt)
    assert trace[-1] == ("result", 3, 3) and brinco.won
    assert {level for _, level, _ in trace} == {1, 2, 3}
