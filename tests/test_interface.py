# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Ayudas de interfaz: printf y Rect.contains."""

import pytest

from pypex import Rect, graphics


def ink(surface, x0, x1, y0, y1):
    """Columnas con algún píxel no negro en la franja indicada."""
    return [x for x in range(x0, x1) if any(surface.get_at((x, y))[:3] != (0, 0, 0) for y in range(y0, y1))]


def test_printf_aligns_inside_the_width(canvas):
    graphics.set_font(graphics.new_font(size=12))
    graphics.printf("ab", 0, 0, 120, "left")
    graphics.printf("ab", 0, 20, 120, "center")
    graphics.printf("ab", 0, 40, 120, "right")
    left, center, right = ink(canvas, 0, 120, 0, 14), ink(canvas, 0, 120, 20, 34), ink(canvas, 0, 120, 40, 54)
    assert left[0] < 4
    assert abs((center[0] + center[-1]) / 2 - 60) <= 2
    assert right[-1] >= 116


def test_printf_wraps_words_and_newlines(canvas):
    font = graphics.set_font(graphics.new_font(size=12))
    words = "uno dos tres cuatro"
    width = font.measure("uno dos")[0] + 2
    assert graphics._wrap(font, words, width) == ["uno dos", "tres", "cuatro"]
    assert graphics._wrap(font, "a\nb", 100) == ["a", "b"]
    assert graphics._wrap(font, "supercalifragilístico", 5) == ["supercalifragilístico"]
    graphics.printf(words, 0, 0, width)
    line = font._font.get_linesize()
    assert ink(canvas, 0, 120, 2 * line, 3 * line)  # se escribió una tercera línea


def test_printf_follows_the_camera(canvas):
    graphics.set_font(graphics.new_font(size=12))
    graphics.translate(60, 0)
    graphics.printf("ab", 0, 0, 30, "left")
    assert ink(canvas, 0, 120, 0, 14)[0] >= 60


def test_printf_errors(canvas):
    with pytest.raises(ValueError, match="align"):
        graphics.printf("x", 0, 0, 10, "justify")
    with pytest.raises(ValueError, match="width"):
        graphics.printf("x", 0, 0, 0)


def test_printf_outside_run():
    with pytest.raises(RuntimeError, match="load"):
        graphics.printf("x", 0, 0, 10)


def test_rect_contains_points_with_exclusive_right_and_bottom_edges():
    button = Rect(10, 20, 100, 30)
    assert button.contains(10, 20) and button.contains(109.9, 49.9)
    assert not button.contains(110, 30) and not button.contains(50, 50)
    assert not button.contains(9.9, 30)
    with pytest.raises(TypeError, match="x"):
        button.contains("10", 20)
