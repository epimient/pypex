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


@pytest.mark.parametrize("name", ["formas", "terreno", "cuevas"])
def test_the_new_examples_run_without_a_screen(name):
    import os
    import subprocess
    import sys
    from pathlib import Path

    example = Path(__file__).resolve().parents[1] / "examples" / name
    result = subprocess.run(
        [sys.executable, "-m", "pypex", "run", "--headless", "--frames", "120", str(example)],
        capture_output=True, text=True, timeout=60,
        env={**os.environ, "SDL_VIDEODRIVER": "dummy", "SDL_AUDIODRIVER": "dummy"},
    )
    assert result.returncode == 0, result.stderr


# --- Canvas (D-067) y get_pixel (D-068) -------------------------------------------


def test_what_is_drawn_on_a_canvas_appears_when_the_canvas_is_drawn(canvas):
    layer = graphics.new_canvas(20, 10)
    graphics.set_canvas(layer)
    assert graphics.get_canvas() is layer
    red(canvas)
    graphics.rectangle("fill", 0, 0, 5, 5)
    graphics.set_canvas()
    assert pixel(canvas, 2, 2) == BLACK  # aún no se ha dibujado en pantalla
    graphics.draw(layer, 50, 30)
    assert pixel(canvas, 52, 32) == RED
    assert pixel(canvas, 60, 32) == BLACK  # el resto del canvas es transparente
    assert graphics.get_canvas() is None and graphics.get_surface() is canvas


def test_replace_opens_holes_and_get_pixel_reads_them(canvas):
    ground = graphics.new_canvas(40, 20)
    ground.clear(0, 1, 0, 1)
    graphics.set_canvas(ground)
    graphics.set_blend_mode("replace")
    graphics.set_color(0, 0, 0, 0)
    graphics.circle("fill", 20, 10, 5)  # un agujero
    graphics.set_canvas()
    assert ground.get_pixel(20, 10) == (0, 0, 0, 0)
    assert ground.get_pixel(2, 2) == (0, 1, 0, 1)
    graphics.set_blend_mode("alpha")
    graphics.draw(ground, 0, 0)
    assert pixel(canvas, 20, 10) == BLACK and pixel(canvas, 2, 2) == (0, 255, 0)


def test_sprites_have_get_pixel_too(canvas, tmp_path):
    image = pygame.Surface((3, 2), pygame.SRCALPHA)
    image.fill((255, 0, 0, 255))
    image.set_at((2, 1), (0, 0, 255, 0))
    pygame.image.save(image, str(tmp_path / "p.png"))
    sprite = graphics.new_sprite("p.png")
    assert sprite.get_pixel(0, 0) == (1, 0, 0, 1)
    assert sprite.get_pixel(2, 1)[3] == 0
    with pytest.raises(ValueError, match="fuera de la imagen"):
        sprite.get_pixel(3, 0)
    with pytest.raises(TypeError, match="x debe ser un entero"):
        sprite.get_pixel(1.5, 0)


def test_canvas_errors_and_frames_start_on_the_screen(canvas):
    layer = graphics.new_canvas(4, 4)
    graphics.set_canvas(layer)
    with pytest.raises(ValueError, match="dentro de sí mismo"):
        graphics.draw(layer, 0, 0)
    graphics._begin_frame()
    assert graphics.get_canvas() is None
    with pytest.raises(TypeError, match="new_canvas"):
        graphics.set_canvas(canvas)
    with pytest.raises(ValueError, match="width debe ser positivo"):
        graphics.new_canvas(0, 5)
    with pytest.raises(TypeError, match="height debe ser un entero"):
        graphics.new_canvas(5, 2.5)


def test_canvas_follows_the_window_scale_and_the_camera(frames):
    import pypex as px

    seen = {}

    def load():
        px.window.set_scale(2)
        layer = px.graphics.new_canvas(10, 10)
        seen["size"] = layer._surface.get_size()
        px.graphics.set_canvas(layer)
        px.graphics.set_color(1, 0, 0)
        px.graphics.rectangle("fill", 0, 0, 10, 10)
        px.graphics.set_canvas()
        seen["layer"] = layer

    def draw():
        px.graphics.scale(2)
        px.graphics.draw(seen["layer"], 5, 5)  # 10×10 del juego, al doble: de 10 a 30
        surface = px.graphics.get_surface()
        seen["inside"] = tuple(surface.get_at((50, 50)))[:3]  # (25, 25) del juego
        seen["outside"] = tuple(surface.get_at((70, 70)))[:3]

    frames([[]], dt=1 / 60)
    px.run("canvas", 160, 120, game={"load": load, "draw": draw})  # pequeña: cabe al doble
    assert seen["size"] == (20, 20)  # nítido: a la escala de la ventana
    assert seen["inside"] == RED and seen["outside"] == BLACK


def test_add_blend_takes_opaque_images_on_the_screen_and_on_a_canvas(canvas, tmp_path):
    # Una imagen sin canal alfa (un degradado de luz guardado opaco) fallaba con «add»
    # (premul_alpha exige alfa); opaca, su color ya está «premultiplicado».
    image = pygame.Surface((4, 4))
    image.fill((40, 50, 60))
    pygame.image.save(image, str(tmp_path / "luz.png"))
    light = graphics.new_sprite("luz.png")
    canvas.fill((10, 10, 10))
    graphics.set_blend_mode("add")
    graphics.draw(light, 0, 0)
    graphics.draw(light, 8, 0, scale_x=2)  # también girada o escalada
    assert pixel(canvas, 1, 1) == (50, 60, 70) and pixel(canvas, 9, 1) == (50, 60, 70)
    layer = graphics.new_canvas(10, 10)
    layer.clear(0.1, 0.1, 0.1, 1)
    graphics.set_canvas(layer)
    graphics.draw(light, 0, 0)
    graphics.set_canvas()
    assert layer.get_pixel(1, 1)[:3] == pytest.approx(((26 + 40) / 255, (26 + 50) / 255, (26 + 60) / 255), abs=0.01)
    graphics.set_blend_mode("alpha")



SHAPES = {
    "rectangle": ("fill", 1, 2, 3, 4), "circle": ("fill", 5, 5, 3), "ellipse": ("fill", 5, 5, 3, 2),
    "arc": ("fill", 5, 5, 3, 0, 1), "line": (1, 2, 3, 4), "print": ("x", 1, 2), "printf": ("x", 1, 2, 30),
}


def test_a_bad_number_is_explained_in_every_shape(canvas):
    for name, good in SHAPES.items():
        for index in (i for i, value in enumerate(good) if not isinstance(value, str)):
            for bad, error in (("7", TypeError), (None, TypeError), (math.nan, ValueError), (math.inf, ValueError)):
                args = list(good)
                args[index] = bad
                for angle in (0, 0.3):  # el camino rápido y el de la transformación
                    graphics.origin()
                    graphics.rotate(angle)
                    with pytest.raises(error, match="debe ser un número"):
                        getattr(graphics, name)(*args)
