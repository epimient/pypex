# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""px.tilemap: leer, consultar, modificar y dibujar mapas de mosaicos."""

from pathlib import Path

import pygame
import pytest

import pypex as px
from pypex import Rect, graphics, tilemap

LEVEL = """
.....
.P.o.
#####
"""


def test_from_text_reads_rows_and_sizes():
    level = tilemap.from_text(LEVEL, tile_size=16)
    assert (level.width, level.height, level.tile_size) == (5, 3, 16)
    assert (level.pixel_width, level.pixel_height) == (80, 48)
    assert str(level) == ".....\n.P.o.\n#####"


def test_get_find_and_default_outside():
    level = tilemap.from_text(LEVEL)
    assert level.get(1, 1) == "P"
    assert level.find("#") == [(c, 2) for c in range(5)]
    assert level.find("z") == []
    assert level.get(-1, 0) == "." and level.get(0, 99, default="#") == "#"
    assert level.inside(4, 2) and not level.inside(5, 2)


def test_set_changes_a_cell_and_validates():
    level = tilemap.from_text(LEVEL)
    level.set(3, 1, ".")
    assert level.find("o") == []
    with pytest.raises(ValueError, match="un solo carácter"):
        level.set(0, 0, "##")
    with pytest.raises(IndexError, match="fuera del mapa"):
        level.set(9, 0, "#")


def test_pixel_and_cell_conversions():
    level = tilemap.from_text(LEVEL, tile_size=32)
    assert level.cell_at(0, 0) == (0, 0)
    assert level.cell_at(31.9, 32) == (0, 1)
    assert level.cell_at(-1, -1) == (-1, -1)  # fuera del mapa, sin errores
    assert level.cell_rect(2, 1) == Rect(64, 32, 32, 32)


def test_cells_in_ignores_cells_only_touched_at_the_edge():
    level = tilemap.from_text(LEVEL, tile_size=32)
    assert level.cells_in(Rect(0, 0, 32, 32)) == [(0, 0)]
    assert level.cells_in(Rect(30, 30, 4, 4)) == [(0, 0), (1, 0), (0, 1), (1, 1)]
    assert level.cells_in(Rect(-10, 0, 5, 5)) == [(-1, 0)]


def test_bad_maps_are_rejected_with_clear_messages():
    with pytest.raises(ValueError, match="fila 2 mide 3"):
        tilemap.from_text("....\n...\n")
    with pytest.raises(ValueError, match="vacío"):
        tilemap.from_text("\n\n")
    with pytest.raises(ValueError, match="tile_size"):
        tilemap.from_text(LEVEL, tile_size=0)
    with pytest.raises(TypeError, match="texto"):
        tilemap.from_text(["....."])


def test_draw_uses_images_offset_and_skips_missing_chars(canvas, tmp_path):
    block = pygame.Surface((8, 8))
    block.fill((255, 0, 0))
    pygame.image.save(block, str(tmp_path / "block.png"))
    level = tilemap.from_text("#.\n.#", tile_size=8)
    level.draw({"#": graphics.new_sprite("block.png")}, x=10, y=20)
    pixel = lambda x, y: tuple(canvas.get_at((x, y)))[:3]
    assert pixel(10, 20) == (255, 0, 0)      # casilla (0, 0)
    assert pixel(18, 20) == (0, 0, 0)        # "." sin imagen
    assert pixel(18, 28) == (255, 0, 0)      # casilla (1, 1)


def test_draw_only_visits_visible_cells(canvas, tmp_path, monkeypatch):
    pygame.image.save(pygame.Surface((32, 32)), str(tmp_path / "t.png"))
    sprite = graphics.new_sprite("t.png")
    drawn = []
    monkeypatch.setattr(graphics, "draw", lambda s, x, y: drawn.append((x, y)))
    level = tilemap.from_text("\n".join(["#" * 100] * 3), tile_size=32)
    level.draw({"#": sprite})  # el lienzo de prueba mide 120×80
    assert len(drawn) < 30 and max(x for x, _ in drawn) < 120


def test_load_reads_relative_to_the_game_folder(frames, tmp_path):
    (tmp_path / "levels").mkdir()
    (tmp_path / "levels" / "1.txt").write_text(LEVEL)
    loaded = []
    frames([])
    px.run(game={"load": lambda: loaded.append(tilemap.load("levels/1.txt"))}, root=tmp_path)
    assert loaded[0].find("P") == [(1, 1)]
    assert loaded[0].path == (tmp_path / "levels" / "1.txt").resolve()


def test_load_errors(frames, tmp_path):
    with pytest.raises(RuntimeError, match="load"):
        tilemap.load("levels/1.txt")
    errors = []

    def load():
        try:
            tilemap.load("nada.txt")
        except FileNotFoundError as error:
            errors.append(str(error))

    frames([])
    px.run(game={"load": load}, root=tmp_path)
    assert "nada.txt" in errors[0] and str(tmp_path) in errors[0]


# --- Niveles de Brinco ------------------------------------------------------

LEVELS = Path(__file__).resolve().parents[1] / "games" / "platformer" / "levels"


def test_brinco_has_three_levels():
    assert sorted(p.name for p in LEVELS.glob("*.txt")) == ["1.txt", "2.txt", "3.txt"]


@pytest.mark.parametrize("path", sorted(LEVELS.glob("*.txt")), ids=lambda p: p.name)
def test_brinco_levels_follow_the_design(path):
    """Sección 7 del diseño: 15 filas, 60-100 columnas, un P y un F, huecos de
    3 como máximo y escalones de 2 como máximo. Tras un hueco de 3 se sube 1
    como mucho: el salto alcanza ≈ 100 px subiendo 1 y ≈ 85 subiendo 2, y
    cruzar 3 mosaicos pide ≈ 80."""
    level = tilemap.from_text(path.read_text())
    assert level.height == 15
    assert 60 <= level.width <= 100
    assert len(level.find("P")) == 1 and len(level.find("F")) == 1
    assert set(str(level)) <= set(".#B^oePF\n")

    def ground(col):
        """Fila superior del suelo que llega hasta abajo, o None si es un hueco."""
        if level.get(col, 14) != "#":
            return None
        row = 14
        while level.get(col, row - 1) == "#":
            row -= 1
        return row

    gap, previous = 0, ground(0)
    for col in range(level.width):
        top = ground(col)
        if top is None:
            gap += 1
            assert gap <= 3, f"hueco de más de 3 mosaicos en la columna {col}"
            continue
        rise = previous - top
        assert rise <= 2, f"escalón de {rise} mosaicos en la columna {col}"
        if gap == 3:
            assert rise <= 1, f"subida de {rise} tras un hueco de 3 en la columna {col}"
        gap, previous = 0, top


def test_brinco_uses_dirt_under_any_solid(frames):
    """Regresión: al cambiar casillas mientras se recorren, la fila 14 quedaba como hierba."""
    from games.platformer import main as brinco

    frames([])
    px.run(game=brinco)
    assert [brinco.level.get(18, row) for row in (12, 13, 14)] == ["#", "d", "d"]


def test_cells_are_integers_and_pixels_finite():
    level = tilemap.from_text("#..\n...\n..#", 16)
    for col, row in ((True, 0), (0.5, 0), (1.0, 0), ("1", 0), (0, None)):
        for call in (level.get, level.inside, level.cell_rect, lambda c, r: level.set(c, r, "x")):
            with pytest.raises(TypeError, match="dos enteros"):
                call(col, row)
    for bad in (float("nan"), float("inf")):
        with pytest.raises(ValueError, match="finito"):
            level.cell_at(bad, 0)
        with pytest.raises(ValueError, match="finito"):
            level.move(Rect(16, 16, 4, 4), 0, bad)
    assert level.get(0, 0) == "#" and level.get(-1, 9) == "." and level.cell_at(20.5, 3) == (1, 0)
