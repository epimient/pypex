# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Colisión rectangular de la API pública."""

import pytest

from pypex import Rect


def test_edges_are_derived_from_position_and_size():
    rect = Rect(10, 20, 30, 40)

    assert (rect.left, rect.top, rect.right, rect.bottom) == (10, 20, 40, 60)
    assert rect.as_tuple() == (10.0, 20.0, 30.0, 40.0)


def test_overlapping_rectangles_collide():
    assert Rect(0, 0, 10, 10).overlaps(Rect(5, 5, 10, 10))
    assert Rect(5, 5, 10, 10).overlaps(Rect(0, 0, 10, 10))


def test_containment_counts_as_collision():
    outer = Rect(0, 0, 100, 100)
    inner = Rect(20, 20, 10, 10)

    assert outer.overlaps(inner)
    assert inner.overlaps(outer)


def test_touching_edges_do_not_collide():
    left = Rect(0, 0, 10, 10)
    right = Rect(10, 0, 10, 10)
    below = Rect(0, 10, 10, 10)

    assert not left.overlaps(right)
    assert not left.overlaps(below)
    assert not right.overlaps(left)


def test_zero_area_never_collides():
    empty = Rect(5, 5, 0, 0)
    solid = Rect(0, 0, 10, 10)

    assert not empty.overlaps(solid)
    assert not solid.overlaps(empty)


def test_negative_coordinates_are_allowed():
    assert Rect(-10, -10, 15, 15).overlaps(Rect(0, 0, 5, 5))


def test_copy_is_independent():
    original = Rect(1, 2, 3, 4)
    copy = original.copy()
    copy.x = 100

    assert original.x == 1
    assert copy == (100, 2, 3, 4)


def test_equality_with_rect_and_tuple():
    assert Rect(1, 2, 3, 4) == Rect(1, 2, 3, 4)
    assert Rect(1, 2, 3, 4) == (1, 2, 3, 4)
    assert Rect(1, 2, 3, 4) != Rect(1, 2, 3, 5)


def test_repr_is_compact():
    assert repr(Rect(1, 2, 3, 4)) == "Rect(1, 2, 3, 4)"
    assert repr(Rect(1.5, 2, 3, 4.25)) == "Rect(1.5, 2, 3, 4.25)"


def test_overlaps_rejects_other_types():
    with pytest.raises(TypeError, match="Rect"):
        Rect(0, 0, 1, 1).overlaps((0, 0, 1, 1))


def test_negative_dimensions_are_rejected():
    with pytest.raises(ValueError, match="width"):
        Rect(0, 0, -1, 1)
    with pytest.raises(ValueError, match="height"):
        Rect(0, 0, 1, -1)


def test_bad_coordinate_types_are_rejected():
    with pytest.raises(TypeError):
        Rect("0", 0, 1, 1)
    with pytest.raises(TypeError):
        Rect(0, 0, True, 1)
