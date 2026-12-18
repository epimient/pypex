# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""px.graphics desde 0.10: formas nuevas (D-065) y rotate/scale (D-066)."""

import math

import pygame
import pytest

from pypex import graphics

RED = (255, 0, 0)
BLACK = (0, 0, 0)


def pixel(surface, x, y):
    return tuple(surface.get_at((x, y)))[:3]


def red(canvas):
    graphics.set_color(1, 0, 0)
    return canvas


# --- Formas (D-065) ---------------------------------------------------------


def test_polygon_fills_its_inside_and_accepts_pairs(canvas):
    red(canvas)
    graphics.polygon("fill", [10, 10, 40, 10, 10, 40])
    assert pixel(canvas, 15, 15) == RED and pixel(canvas, 38, 38) == BLACK
    graphics.set_color(0, 1, 0)
    graphics.polygon("line", [(60, 10), (100, 10), (100, 50), (60, 50)])
    assert pixel(canvas, 80, 10) == (0, 255, 0) and pixel(canvas, 80, 30) == BLACK


def test_polygon_and_points_reject_bad_vertices(canvas):
    with pytest.raises(ValueError, match="al menos 3"):
        graphics.polygon("fill", [0, 0, 10, 10])
    with pytest.raises(ValueError, match="número par"):
        graphics.polygon("fill", [0, 0, 10, 10, 5])
    with pytest.raises(TypeError, match="lista de coordenadas"):
        graphics.polygon("fill", "0,0,1,1,2,2")
    with pytest.raises(TypeError, match="x debe ser un número"):
        graphics.points([("a", 1)])
    with pytest.raises(ValueError, match="Modo desconocido"):
        graphics.polygon("filled", [0, 0, 1, 0, 0, 1])


def test_ellipse_is_wider_than_tall(canvas):
    red(canvas)
    graphics.ellipse("fill", 60, 40, 30, 10)
    assert pixel(canvas, 85, 40) == RED  # dentro, a lo ancho
    assert pixel(canvas, 60, 55) == BLACK  # fuera, a lo alto
    with pytest.raises(ValueError, match="radius_y debe ser positivo"):
        graphics.ellipse("fill", 0, 0, 5, 0)


def test_arc_fill_is_a_pie_and_line_only_the_curve(canvas):
    red(canvas)
    graphics.arc("fill", 30, 40, 20, 0, math.pi / 2)  # de la derecha hacia abajo
    assert pixel(canvas, 37, 47) == RED
    assert pixel(canvas, 23, 33) == BLACK  # cuarto opuesto
    graphics.arc("line", 90, 40, 20, 0, math.pi)
    assert pixel(canvas, 90, 60) == RED and pixel(canvas, 90, 45) == BLACK


def test_points_paint_single_pixels(canvas):
    red(canvas)
    graphics.points([5, 5, 7, 9])
    assert pixel(canvas, 5, 5) == RED and pixel(canvas, 7, 9) == RED and pixel(canvas, 6, 6) == BLACK


def test_new_shapes_follow_the_window_scale(canvas):
    graphics._scale = 2  # como px.window.set_scale(2)
    red(canvas)
    graphics.polygon("fill", [5, 5, 15, 5, 5, 15])
    assert pixel(canvas, 12, 12) == RED  # (6, 6) del juego
    graphics.points([40, 30])
    assert pixel(canvas, 81, 61) == RED  # cada punto mide 2×2 en la ventana


# --- rotate, scale y puntos transformados (D-066) -----------------------------


def test_rotate_turns_a_rectangle_clockwise(canvas):
    red(canvas)
    graphics.translate(50, 10)
    graphics.rotate(math.pi / 2)
    graphics.rectangle("fill", 0, 0, 20, 4)  # girado: ahora va hacia abajo
    assert pixel(canvas, 48, 20) == RED
    assert pixel(canvas, 60, 12) == BLACK


def test_scale_zooms_shapes_sprites_text_and_line_width(canvas, tmp_path):
    image = pygame.Surface((2, 2))
    image.fill((0, 0, 255))
    pygame.image.save(image, str(tmp_path / "b.png"))
    graphics.scale(3)
    red(canvas)
    graphics.rectangle("fill", 0, 0, 4, 4)
    assert pixel(canvas, 11, 11) == RED and pixel(canvas, 13, 13) == BLACK
    graphics.draw(graphics.new_sprite("b.png"), 10, 0)
    assert pixel(canvas, 35, 5) == (0, 0, 255)
    graphics.circle("fill", 30, 20, 4)
    assert pixel(canvas, 100, 60) == RED  # radio 12 en pantalla
    graphics.set_color(0, 1, 0)
    graphics.print("Hola", 0, 20)
    assert any(pixel(canvas, x, y) == (0, 255, 0) for x in range(0, 120) for y in range(60, 80))


def test_uneven_scale_turns_circles_into_ellipses(canvas):
    red(canvas)
    graphics.scale(2, 1)
    graphics.circle("fill", 30, 40, 10)
    assert pixel(canvas, 78, 40) == RED  # 18 a la derecha: dentro (radio 20 en x)
    assert pixel(canvas, 60, 52) == BLACK  # 12 abajo: fuera (radio 10 en y)


def test_points_under_the_mouse_and_back(canvas):
    graphics.translate(60, 40)
    graphics.scale(2)
    graphics.rotate(math.pi / 2)
    x, y = graphics.transform_point(5, 0)
    assert (x, y) == pytest.approx((60, 50))
    assert graphics.inverse_transform_point(x, y) == pytest.approx((5, 0))
    graphics.origin()
    assert graphics.inverse_transform_point(7, 8) == (7, 8)


def test_push_and_pop_keep_rotation_and_scale(canvas):
    graphics.push()
    graphics.scale(2)
    graphics.rotate(1)
    graphics.pop()
    assert graphics.transform_point(3, 4) == (3, 4)


def test_visible_area_with_zoom(canvas):
    graphics.scale(2)
    assert graphics._visible_area() == pytest.approx((0, 0, 60, 40))
    graphics.rotate(math.pi)
    left, top, width, height = graphics._visible_area()
    assert (left, top, width, height) == pytest.approx((-60, -40, 60, 40))


def test_rotated_sprites_and_particles_draw(canvas, tmp_path):
    image = pygame.Surface((4, 2))
    image.fill((0, 0, 255))
    pygame.image.save(image, str(tmp_path / "b.png"))
    graphics.translate(60, 40)
    graphics.rotate(math.pi / 2)
    graphics.draw(graphics.new_sprite("b.png"), 0, 0)  # 4 a lo ancho → 4 hacia abajo
    assert pixel(canvas, 59, 42) == (0, 0, 255)
    sparks = graphics.new_particle_system(colors=[(1, 1, 1)], speed=0, life=1, size=2)
    sparks.emit(1, 10, 0)
    graphics.draw(sparks)
    assert any(pixel(canvas, x, y) == (255, 255, 255) for x in range(58, 64) for y in range(47, 53))  # cerca de (60, 50)


def test_bad_transforms(canvas):
    with pytest.raises(ValueError, match="no puede ser 0"):
        graphics.scale(0)
    with pytest.raises(TypeError, match="angle debe ser un número"):
        graphics.rotate("90")
    with pytest.raises(TypeError, match="sy debe ser un número"):
        graphics.scale(1, "2")


def test_every_frame_starts_without_rotation_or_zoom(canvas):
    graphics.scale(2)
    graphics.rotate(1)
    graphics._begin_frame()
    assert graphics.transform_point(3, 4) == (3, 4)


def test_shapes_example_runs_without_a_screen():
    import os
    import subprocess
    import sys
    from pathlib import Path

    example = Path(__file__).resolve().parents[1] / "examples" / "formas"
    result = subprocess.run(
        [sys.executable, "-m", "pypex", "run", "--headless", "--frames", "120", str(example)],
        capture_output=True, text=True, timeout=60,
        env={**os.environ, "SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"},
    )
    assert result.returncode == 0, result.stderr
