# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Opciones de ``draw``: ``color=`` (desde 0.11, D-073) y ``centered=`` (desde 0.12, D-074)."""

import math

import pygame
import pytest

from pypex import graphics


@pytest.fixture
def make(canvas, tmp_path):
    def make(color, alpha=True):
        image = pygame.Surface((8, 8), pygame.SRCALPHA if alpha else 0)
        image.fill(color)
        pygame.image.save(image, str(tmp_path / "a.png"))
        return graphics.new_sprite("a.png")
    return make


def near(surface, color, at=(14, 14)):
    return tuple(surface.get_at(at))[:3] == pytest.approx(color, abs=2)


@pytest.mark.parametrize("options", [{}, {"scale_x": 2}, {"angle": math.pi / 2, "origin_x": 4, "origin_y": 4},
                                     {"flip_x": True}])
@pytest.mark.parametrize("alpha", [True, False])
def test_the_color_multiplies_the_image(canvas, make, options, alpha):
    sprite = make((200, 100, 255), alpha)
    graphics.draw(sprite, 12, 12, color=(0.5, 1, 0), **options)
    assert near(canvas, (100, 100, 0))
    graphics.draw(sprite, 12, 12, **options)  # la imagen guardada no cambia
    assert near(canvas, (200, 100, 255))


def test_it_also_works_under_the_camera(canvas, make):
    sprite = make((255, 255, 255))
    graphics.push()
    graphics.scale(2)
    graphics.draw(sprite, 5, 5, color=(1, 0, 0))
    graphics.pop()
    assert near(canvas, (255, 0, 0))


@pytest.mark.parametrize("alpha", [True, False])
def test_the_fourth_channel_makes_it_transparent(canvas, make, alpha):
    sprite = make((255, 255, 255), alpha)
    graphics.clear(0, 0, 1)
    graphics.draw(sprite, 10, 10, color=(1, 1, 1, 0.5))
    assert near(canvas, (128, 128, 255))
    graphics.clear(0, 0, 0)
    graphics.set_blend_mode("add")
    graphics.draw(sprite, 10, 10, color=(1, 0, 0, 0.5))
    graphics.set_blend_mode("alpha")
    assert near(canvas, (128, 0, 0))


def test_set_color_still_does_not_change_images(canvas, make):
    sprite = make((255, 255, 255))
    graphics.set_color(1, 0, 0, 0.5)
    graphics.draw(sprite, 10, 10)
    assert near(canvas, (255, 255, 255))


def test_wrong_colors(canvas, make):
    sprite = make((255, 255, 255))
    for color, error in (("rojo", TypeError), (3, TypeError), ((1, "0", 0), TypeError),
                         ((1, 0), ValueError), ((2, 0, 0), ValueError)):
        with pytest.raises(error):
            graphics.draw(sprite, 0, 0, color=color)
    with pytest.raises(TypeError, match="color"):
        graphics.draw(graphics.new_particle_system(), color=(1, 0, 0))


def test_each_image_remembers_its_last_colors_and_no_more(canvas, make, monkeypatch):
    sprite = make((255, 255, 255))
    made = []
    original = graphics._tinted
    monkeypatch.setattr(graphics, "_tinted", lambda image, tint: made.append(tint) or original(image, tint))
    for _ in range(5):
        graphics.draw(sprite, 10, 10, color=(1, 0, 0))
        graphics.draw(sprite, 10, 10, color=(1, 0, 0), scale_x=2)
    assert len(made) == 1
    for step in range(50):  # un color que se desvanece, y el fijo entre medias
        graphics.draw(sprite, 10, 10, color=(0, step / 50, 1))
        graphics.draw(sprite, 10, 10, color=(1, 0, 0))
    assert near(canvas, (255, 0, 0))
    assert len(made) == 51 and len(sprite._tints) == graphics.MAX_TINTS


def test_a_tinted_canvas_shows_what_was_drawn_last(canvas):
    paper = graphics.new_canvas(8, 8)
    for color, expected in (((1, 1, 1), (255, 0, 0)), ((0.5, 1, 1), (128, 0, 0))):
        paper.clear(*color, 1)
        graphics.draw(paper, 10, 10, color=(1, 0, 0))
        assert near(canvas, expected)


# --- centered (desde 0.12, D-074) -----------------------------------------------


@pytest.mark.parametrize("options", [{}, {"angle": 0.7}, {"scale_x": 3, "scale_y": 2}, {"scale_x": -2, "scale_y": 1},
                                     {"flip_x": True}, {"color": (0.5, 1, 1)}])
@pytest.mark.parametrize("area", [None, (1, 2, 5, 3)])
@pytest.mark.parametrize("zoom", [1, 2])
def test_centered_is_the_same_as_the_origin_in_the_middle(canvas, tmp_path, options, area, zoom):
    image = pygame.Surface((9, 7), pygame.SRCALPHA)  # medidas impares: el centro cae en medio píxel
    for x in range(9):
        for y in range(7):
            image.set_at((x, y), (x * 28, y * 36, 120, 255))
    pygame.image.save(image, str(tmp_path / "b.png"))
    sprite = graphics.new_sprite("b.png")
    quad = None if area is None else graphics.new_quad(*area)
    width, height = (9, 7) if area is None else area[2:]
    shots = []
    for where in ({"centered": True}, {"origin_x": width / 2, "origin_y": height / 2}):
        graphics.clear(0, 0, 0)
        graphics.push()
        graphics.scale(zoom)
        graphics.draw(sprite, 30.5, 20, quad=quad, **options, **where)
        graphics.pop()
        shots.append(pygame.image.tobytes(canvas, "RGB"))
    assert shots[0] == shots[1] and any(shots[0])


def test_centered_puts_the_middle_at_x_y(canvas, make):
    graphics.draw(make((255, 255, 255)), 40, 30, centered=True)  # 8×8: de 36 a 43 y de 26 a 33
    assert near(canvas, (255, 255, 255), (36, 26)) and near(canvas, (255, 255, 255), (43, 33))
    assert near(canvas, (0, 0, 0), (35, 26)) and near(canvas, (0, 0, 0), (44, 33))


def test_wrong_centered(canvas, make):
    sprite = make((255, 255, 255))
    for options in ({"centered": 1}, {"centered": True, "origin_x": 4}):
        with pytest.raises(TypeError, match="centered"):
            graphics.draw(sprite, 0, 0, **options)
    with pytest.raises(TypeError, match="centered"):
        graphics.draw(graphics.new_particle_system(), centered=True)
