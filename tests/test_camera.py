# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Cámara: translate, push, pop y origin en px.graphics."""

import pygame
import pytest

import pypex as px
from pypex import graphics, tilemap

from .conftest import key, playing


def pixel(surface, x, y):
    return tuple(surface.get_at((x, y)))[:3]


def test_translate_moves_shapes_sprites_and_text(canvas, tmp_path):
    graphics.translate(10, 5)
    graphics.set_color(1, 0, 0)
    graphics.rectangle("fill", 0, 0, 2, 2)
    assert pixel(canvas, 10, 5) == (255, 0, 0)
    assert pixel(canvas, 0, 0) == (0, 0, 0)

    image = pygame.Surface((2, 2))
    image.fill((0, 0, 255))
    pygame.image.save(image, str(tmp_path / "b.png"))
    graphics.draw(graphics.new_sprite("b.png"), 20, 0)
    assert pixel(canvas, 30, 5) == (0, 0, 255)


def test_translate_accumulates_and_push_pop_restore(canvas):
    graphics.translate(10, 0)
    graphics.push()
    graphics.translate(5, 5)
    assert graphics._visible_area()[:2] == (-15, -5)
    graphics.pop()
    assert graphics._visible_area()[:2] == (-10, 0)
    graphics.origin()
    assert graphics._visible_area()[:2] == (0, 0)


def test_clear_ignores_the_camera(canvas):
    graphics.translate(50, 50)
    graphics.clear(0, 1, 0)
    assert pixel(canvas, 0, 0) == (0, 255, 0)


def test_pop_without_push_is_an_error(canvas):
    with pytest.raises(RuntimeError, match="push"):
        graphics.pop()


def test_bad_translate_values_and_outside_run():
    with pytest.raises(RuntimeError, match="load"):
        graphics.translate(1, 1)
    with pytest.raises(RuntimeError, match="load"):
        graphics.push()


def test_bad_translate_types(canvas):
    with pytest.raises(TypeError, match="dx"):
        graphics.translate("10", 0)


def test_each_frame_starts_without_offset(frames):
    """Como en LÖVE: un translate sin pop no se acumula entre fotogramas."""
    seen = []

    def draw():
        seen.append(graphics._visible_area()[:2])
        graphics.push()
        graphics.translate(-100, 0)

    frames([[], []])
    px.run(game={"draw": draw})
    assert seen == [(0, 0), (0, 0), (0, 0)]


def test_tilemap_draws_only_what_the_camera_sees(canvas, monkeypatch, tmp_path):
    pygame.image.save(pygame.Surface((32, 32)), str(tmp_path / "t.png"))
    sprite = graphics.new_sprite("t.png")
    level = tilemap.from_text("\n".join(["#" * 100] * 3), tile_size=32)
    drawn = []
    monkeypatch.setattr(graphics, "draw", lambda s, x, y: drawn.append(x))
    graphics.translate(-1000, 0)  # vista de x=1000 a x=1120
    level.draw({"#": sprite})
    assert min(drawn) == 992 and max(drawn) == 1088  # columnas 31 a 34


def test_brinco_camera_follows_and_stays_inside_the_level(frames):
    from games.platformer import main as brinco

    frames([])
    px.run(game=playing(brinco))
    box = brinco.player["box"]
    box.x = 900
    assert brinco.camera_x() == 900 + box.width / 2 - brinco.WIDTH / 2  # centrada
    box.x = brinco.level.pixel_width - box.width
    assert brinco.camera_x() == brinco.level.pixel_width - brinco.WIDTH  # no pasa del final
    box.x = 0
    assert brinco.camera_x() == 0  # ni del principio
