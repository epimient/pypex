# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""px.graphics: formas, colores, sprites, fuentes y texto."""

from pathlib import Path

import pygame
import pytest

from pypex import graphics


def save_png(path: Path, size=(4, 4), color=(255, 0, 0, 255)) -> None:
    image = pygame.Surface(size, pygame.SRCALPHA)
    image.fill(color)
    pygame.image.save(image, str(path))


def pixel(surface, x, y):
    return tuple(surface.get_at((x, y)))[:3]


def ink_width(surface) -> int:
    width, height = surface.get_size()
    return 1 + max(
        (x for x in range(width) for y in range(height) if pixel(surface, x, y) != (0, 0, 0)),
        default=-1,
    )


def test_filled_rectangle_uses_the_current_color(canvas):
    graphics.set_color(1, 0, 0)
    graphics.rectangle("fill", 2, 2, 4, 4)
    assert pixel(canvas, 3, 3) == (255, 0, 0)
    assert pixel(canvas, 0, 0) == (0, 0, 0)


def test_line_rectangle_leaves_the_center_untouched(canvas):
    graphics.set_color(0, 1, 0)
    graphics.rectangle("line", 4, 4, 8, 8)
    assert pixel(canvas, 4, 4) == (0, 255, 0)
    assert pixel(canvas, 8, 8) == (0, 0, 0)


def test_coordinates_are_rounded_to_pixels(canvas):
    graphics.set_color(0, 0, 1)
    graphics.rectangle("fill", 10.4, 10.6, 2.2, 2.2)
    assert pixel(canvas, 10, 11) == (0, 0, 255)


def test_clear_and_size(canvas):
    graphics.clear(1, 1, 1)
    assert pixel(canvas, 119, 79) == (255, 255, 255)
    assert (graphics.get_width(), graphics.get_height()) == (120, 80)
    assert graphics.get_surface() is canvas


def test_bad_colors_and_modes_are_rejected(canvas):
    with pytest.raises(ValueError, match="0.0–1.0"):
        graphics.set_color(255, 0, 0)
    with pytest.raises(TypeError, match="número"):
        graphics.set_color("rojo", 0, 0)
    with pytest.raises(ValueError, match="fill"):
        graphics.rectangle("solid", 0, 0, 4, 4)


def test_sprite_loads_and_draws_from_top_left(canvas, tmp_path):
    save_png(tmp_path / "block.png", size=(3, 5), color=(0, 0, 255, 255))
    sprite = graphics.new_sprite("block.png")
    assert (sprite.width, sprite.height) == (3, 5)
    assert sprite.path == (tmp_path / "block.png").resolve()
    graphics.draw(sprite, 10.6, 5.4)
    assert pixel(canvas, 11, 5) == (0, 0, 255)
    assert pixel(canvas, 10, 5) == (0, 0, 0)


def test_sprite_transparency_is_respected(canvas, tmp_path):
    image = pygame.Surface((2, 1), pygame.SRCALPHA)
    image.set_at((0, 0), (255, 0, 0, 255))
    image.set_at((1, 0), (0, 0, 0, 0))
    pygame.image.save(image, str(tmp_path / "half.png"))
    graphics.clear(0, 1, 0)
    graphics.draw(graphics.new_sprite("half.png"), 0, 0)
    assert pixel(canvas, 0, 0) == (255, 0, 0)
    assert pixel(canvas, 1, 0) == (0, 255, 0)


def test_absolute_sprite_path_ignores_root(canvas, tmp_path):
    other = tmp_path / "otra"
    other.mkdir()
    save_png(other / "x.png")
    assert graphics.new_sprite(other / "x.png").path == other / "x.png"


def test_missing_sprite_names_path_and_game_folder(canvas, tmp_path):
    with pytest.raises(FileNotFoundError) as error:
        graphics.new_sprite("assets/nada.png")
    assert "assets/nada.png" in str(error.value)
    assert str(tmp_path) in str(error.value)


def test_draw_rejects_plain_surfaces(canvas):
    with pytest.raises(TypeError, match="new_sprite"):
        graphics.draw(pygame.Surface((2, 2)), 0, 0)


def test_print_uses_default_font_and_set_font_changes_size(canvas):
    graphics.print("Hola", 0, 0)
    small = ink_width(canvas)
    assert small > 0
    graphics.clear()
    graphics.set_font(graphics.new_font(size=40))
    graphics.print("Hola", 0, 0)
    assert ink_width(canvas) > small


def test_font_measure_and_errors(canvas):
    font = graphics.new_font(size=20)
    width, height = font.measure("Hola")
    assert width > 0 and height > 0
    assert font.path is None and font.size == 20
    with pytest.raises(ValueError, match="positivo"):
        graphics.new_font(size=0)
    with pytest.raises(FileNotFoundError, match="nada.ttf"):
        graphics.new_font("nada.ttf")
    with pytest.raises(TypeError, match="new_font"):
        graphics.set_font("Arial")


def test_default_font_is_the_bundled_noto_sans_scaled_like_pygame(canvas):
    """D-042: sin ruta, Noto Sans Bold incluida, al tamaño de la antigua por defecto."""
    assert graphics._DEFAULT_FONT_FILE.is_file()
    bundled = pygame.font.Font(str(graphics._DEFAULT_FONT_FILE), round(20 * 0.6875))
    font = graphics.new_font(size=20)
    assert font.measure("Empezar oleada") == bundled.size("Empezar oleada")
    old_width = pygame.font.Font(None, 20).size("Oro: 60  Vidas: 10  ¡Mapa superado!")[0]
    new_width = font.measure("Oro: 60  Vidas: 10  ¡Mapa superado!")[0]
    assert abs(new_width - old_width) <= old_width * 0.1


def test_graphics_only_works_while_the_game_runs():
    with pytest.raises(RuntimeError, match="load"):
        graphics.rectangle("fill", 0, 0, 1, 1)
    with pytest.raises(RuntimeError, match="load"):
        graphics.new_sprite("x.png")


def test_rectangle_respects_alpha(canvas):
    """Contrato de set_color: el canal a también se aplica a las formas."""
    graphics.clear(1, 1, 1)
    graphics.set_color(0, 0, 0, 0.5)
    graphics.rectangle("fill", 0, 0, 4, 4)
    r, g, b = tuple(canvas.get_at((1, 1)))[:3]
    assert 120 <= r <= 135 and r == g == b
    graphics.set_color(0, 0, 0, 0.5)
    graphics.rectangle("line", 10, 10, 6, 6)
    assert 120 <= canvas.get_at((10, 10))[0] <= 135
    assert canvas.get_at((12, 12))[0] == 255   # el contorno no rellena
