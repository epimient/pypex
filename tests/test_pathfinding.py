# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""TileMap.find_path: camino más corto entre casillas, en 4 direcciones."""

import time

import pytest

from pypex import tilemap

ROOM = """
S.#....
..#.##.
..#..#.
.....#C
"""


@pytest.fixture
def room():
    return tilemap.from_text(ROOM)


def is_valid(level, path, solid):
    steps = zip(path, path[1:])
    return all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 for a, b in steps) and all(
        level.get(*cell) not in solid for cell in path[1:]
    )


def test_finds_the_shortest_path_around_walls(room):
    start, goal = room.find("S")[0], room.find("C")[0]
    path = room.find_path(start, goal, solid="#")
    assert path[0] == start and path[-1] == goal
    assert is_valid(room, path, "#")
    # Baja para pasar bajo la primera pared y sube a la fila 0 para rodear la segunda.
    assert len(path) - 1 == 15


def test_same_map_always_gives_the_same_path():
    open_field = tilemap.from_text("\n".join(["." * 8] * 6))
    first = open_field.find_path((0, 0), (7, 5))
    assert all(open_field.find_path((0, 0), (7, 5)) == first for _ in range(5))
    assert len(first) == 7 + 5 + 1


def test_start_equal_goal_and_blocked_cases(room):
    assert room.find_path((1, 1), (1, 1)) == [(1, 1)]
    assert room.find_path((0, 0), (2, 0)) is None          # la meta es sólida
    closed = tilemap.from_text("..#..\n..#..")
    assert closed.find_path((0, 0), (4, 0)) is None        # no hay paso


def test_start_may_be_solid_so_things_can_get_out():
    level = tilemap.from_text("T...")
    assert level.find_path((0, 0), (3, 0), solid="T") == [(0, 0), (1, 0), (2, 0), (3, 0)]


def test_solid_characters_are_chosen_by_the_game(room):
    room.set(3, 0, "T")
    with_towers = room.find_path((3, 3), (3, 0), solid="#T")
    without = room.find_path((3, 3), (3, 0), solid="#")
    assert with_towers is None and without is not None


def test_bad_arguments(room):
    with pytest.raises(ValueError, match="fuera del mapa"):
        room.find_path((0, 0), (99, 0))
    with pytest.raises(TypeError, match="start"):
        room.find_path([0, 0], (1, 1))
    with pytest.raises(TypeError, match="goal"):
        room.find_path((0, 0), (1.0, 1))
    with pytest.raises(TypeError, match="solid"):
        room.find_path((0, 0), (1, 1), solid=None)


def test_large_map_is_fast():
    """Plan 0.3: un mapa de 30×20 se resuelve muy por debajo de un fotograma."""
    rows = ["." * 30 for _ in range(20)]
    # Un laberinto en zigzag: paredes alternas con un hueco en un extremo.
    for row in range(1, 19, 2):
        gap = 29 if row % 4 == 1 else 0
        rows[row] = "".join("." if col == gap else "#" for col in range(30))
    level = tilemap.from_text("\n".join(rows))
    begin = time.perf_counter()
    for _ in range(20):
        path = level.find_path((0, 0), (29, 19), solid="#")  # el camino recorre todo el zigzag
    per_call = (time.perf_counter() - begin) / 20
    assert path is not None and is_valid(level, path, "#")
    assert per_call < 0.004, f"{per_call * 1000:.2f} ms por búsqueda"
