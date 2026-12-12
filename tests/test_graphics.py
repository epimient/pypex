"""Servicio de dibujo mínimo sobre una superficie de Pygame."""

import pygame
import pytest

from pypex import Graphics


@pytest.fixture
def surface():
    return pygame.Surface((32, 32))


def test_filled_rectangle_uses_the_current_color(surface):
    graphics = Graphics(surface)
    graphics.set_color(1.0, 0.0, 0.0)
    graphics.rectangle("fill", 2, 2, 4, 4)

    assert tuple(surface.get_at((3, 3)))[:3] == (255, 0, 0)
    assert tuple(surface.get_at((0, 0)))[:3] == (0, 0, 0)


def test_line_rectangle_leaves_the_center_untouched(surface):
    graphics = Graphics(surface)
    graphics.set_color(0.0, 1.0, 0.0)
    graphics.rectangle("line", 4, 4, 8, 8)

    assert tuple(surface.get_at((4, 4)))[:3] == (0, 255, 0)
    assert tuple(surface.get_at((8, 8)))[:3] == (0, 0, 0)


def test_clear_fills_the_whole_canvas(surface):
    graphics = Graphics(surface)
    graphics.clear((1.0, 1.0, 1.0))

    assert tuple(surface.get_at((0, 0)))[:3] == (255, 255, 255)
    assert tuple(surface.get_at((31, 31)))[:3] == (255, 255, 255)


def test_colors_outside_zero_to_one_are_rejected(surface):
    graphics = Graphics(surface)
    with pytest.raises(ValueError, match="0.0–1.0"):
        graphics.set_color(255, 0, 0)


def test_unknown_rectangle_mode_is_rejected(surface):
    graphics = Graphics(surface)
    with pytest.raises(ValueError, match="fill"):
        graphics.rectangle("solid", 0, 0, 4, 4)


def test_clear_rejects_malformed_colors(surface):
    graphics = Graphics(surface)
    with pytest.raises(TypeError, match="color"):
        graphics.clear((1.0, 0.0))


def test_coordinates_are_logical_pixels(surface):
    graphics = Graphics(surface)
    graphics.set_color(0.0, 0.0, 1.0)
    graphics.rectangle("fill", 10.4, 10.6, 2.2, 2.2)

    assert tuple(surface.get_at((10, 11)))[:3] == (0, 0, 255)
