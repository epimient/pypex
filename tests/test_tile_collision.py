# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""TileMap.move: moverse contra casillas sólidas sin atravesarlas."""

import pytest

import pypex as px
from pypex import Rect, tilemap

from .conftest import key, playing

# Casillas de 10 px. Suelo en la fila 4, pared en la columna 6, techo en la 0.
ROOM = """
########
#......#
#......#
#......#
########
"""


@pytest.fixture
def room():
    return tilemap.from_text(ROOM, tile_size=10)


def test_free_movement_is_exact(room):
    box = Rect(15, 15, 4, 4)
    hit = room.move(box, 7, -3)
    assert (box.x, box.y) == (22, 12) and not hit


def test_lands_on_the_floor_and_reports_bottom(room):
    box = Rect(20, 20, 6, 6)
    hit = room.move(box, 0, 50)
    assert box.bottom == 40 and hit.bottom and not (hit.top or hit.left or hit.right)


def test_hits_ceiling_and_walls(room):
    box = Rect(20, 20, 6, 6)
    assert room.move(box, 0, -50).top and box.top == 10
    assert room.move(box, 99, 0).right and box.right == 70
    assert room.move(box, -99, 0).left and box.left == 10


def test_slides_along_the_floor_while_pushing_into_it(room):
    box = Rect(20, 34, 6, 6)  # apoyado en el suelo
    hit = room.move(box, 15, 5)
    assert (box.x, box.bottom) == (35, 40) and hit.bottom and not hit.right


def test_never_tunnels_through_a_thin_wall_even_when_very_fast():
    level = tilemap.from_text("....#....\n....#....", tile_size=32)
    box = Rect(0, 0, 4, 4)
    hit = level.move(box, 10_000, 0)
    assert hit.right and box.right == 128


def test_only_listed_characters_are_solid(room):
    level = tilemap.from_text("..B..\n.....", tile_size=10)
    box = Rect(0, 0, 4, 4)
    assert not level.move(box, 30, 0, solid="#")
    box = Rect(0, 0, 4, 4)
    assert level.move(box, 30, 0, solid="#B").right and box.right == 20


def test_outside_the_map_is_empty(room):
    box = Rect(20, 20, 4, 4)
    room.move(box, 0, 0)
    level = tilemap.from_text("..\n..", tile_size=10)
    box = Rect(5, 5, 4, 4)
    assert not level.move(box, 0, 500) and box.y == 505


def test_hit_repr_and_bad_arguments(room):
    box = Rect(20, 20, 6, 6)
    assert repr(room.move(box, 0, 99)) == "Hit(bottom)"
    with pytest.raises(TypeError, match="Rect"):
        room.move((20, 20, 6, 6), 1, 0)
    with pytest.raises(TypeError, match="dy"):
        room.move(box, 1, "2")
    with pytest.raises(TypeError, match="solid"):
        room.move(box, 1, 0, solid=["#"])


# --- Brinco -----------------------------------------------------------------


def play(frames, events, dt):
    from games.platformer import main as brinco

    trace = []

    def update(step):
        brinco.update(step)
        trace.append((brinco.player["box"].copy(), brinco.player["on_ground"]))

    frames(events, dt=dt)
    px.run(game=playing(brinco, update=update))
    return brinco, trace


@pytest.mark.parametrize("dt", [1 / 60, 0.1])
def test_brinco_stands_on_the_ground_with_any_dt(frames, dt):
    brinco, trace = play(frames, [[]] * 30, dt)
    floor = brinco.level.cell_rect(2, 13).top
    assert trace[-1][1] and trace[-1][0].bottom == floor


@pytest.mark.parametrize("dt", [1 / 60, 0.1])
def test_brinco_jump_height_matches_the_design(frames, dt):
    """≈ 90 px con salto completo (sección 4), también con el dt máximo."""
    events = [[], [], [key("space")], *[[]] * int(1.2 / dt)]
    brinco, trace = play(frames, events, dt)
    floor = trace[0][0].bottom
    height = floor - min(box.bottom for box, _ in trace)
    assert 86 <= height <= 91
    assert trace[-1][1]  # vuelve a aterrizar


def test_brinco_short_press_jumps_lower(frames):
    dt = 1 / 60
    long = play(frames, [[], [key("space")], *[[]] * 60], dt)[1]
    short = play(frames, [[], [key("space")], *[[]] * 5, [key("space", down=False)], *[[]] * 60], dt)[1]
    peak = lambda trace: trace[0][0].bottom - min(box.bottom for box, _ in trace)
    assert peak(short) < peak(long) * 0.7


def test_brinco_jump_buffer_and_coyote_time(frames):
    from games.platformer import main as brinco

    dt = 1 / 60
    # Salto anticipado: se pulsa en el aire, justo antes de aterrizar.
    frames([[]] * 10, dt=dt)
    px.run(game=playing(brinco))
    p = brinco.player
    p["box"].y -= 5; p["vy"] = 300.0; p["on_ground"] = False; p["since_ground"] = 1.0
    brinco.keypressed("space")
    for _ in range(6):
        brinco.update(dt)
    assert p["vy"] < 0, "la pulsación previa debía saltar al aterrizar"

    # Margen al borde: se pulsa poco después de dejar de pisar suelo.
    frames([[]] * 10, dt=dt)
    px.run(game=playing(brinco))
    p = brinco.player
    p["since_ground"] = 0.05; p["box"].y -= 20
    brinco.keypressed("space")
    brinco.update(dt)
    assert p["vy"] < 0
    # ...pero no si ha pasado demasiado.
    p["since_ground"] = 0.5; p["vy"] = 100.0
    brinco.keypressed("space")
    brinco.update(dt)
    assert p["vy"] > 0


@pytest.mark.parametrize("dt", [1 / 60, 0.1])
def test_brinco_walls_stop_the_player(frames, dt):
    """El escalón de las columnas 18-20 frena al personaje si no salta."""
    from games.platformer import main as brinco

    frames([[]] * 5, dt=dt)
    px.run(game=playing(brinco))
    brinco.player["box"].x = 16 * 32
    for _ in range(int(2 / dt)):
        brinco.player["moving"] = True
        box = brinco.player["box"]
        hit = brinco.level.move(box, brinco.PLAYER_SPEED * dt, 0, solid=brinco.SOLID)
    assert hit.right and box.right == 18 * 32


def test_brinco_falling_into_a_gap_respawns(frames):
    from games.platformer import main as brinco

    frames([[]] * 5, dt=0.1)
    px.run(game=playing(brinco))
    brinco.player["box"].x = 12 * 32 + 8  # sobre el primer hueco
    for _ in range(20):
        brinco.update(0.1)
    start = brinco.new_player()["box"]
    assert brinco.player["box"] == start or brinco.player["box"].x < 3 * 32
