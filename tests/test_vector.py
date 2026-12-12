"""Vectores de posición."""

import pytest

from pypex import Entity, Vec2


def test_entity_position_is_a_vec2():
    entity = Entity(x=10, y=20)
    assert isinstance(entity.position, Vec2)
    assert entity.position == (10, 20)


def test_arithmetic_returns_new_vectors():
    start = Vec2(2, 3)

    assert start + Vec2(1, 1) == (3, 4)
    assert start - Vec2(1, 1) == (1, 2)
    assert start * 2 == (4, 6)
    assert 2 * start == (4, 6)
    assert start == (2, 3)


def test_components_are_mutable_and_independent_from_copies():
    start = Vec2(5, 5)
    copy = start.copy()
    copy.x = 100

    assert start.x == 5
    assert copy.x == 100


def test_iteration_and_tuple_conversion():
    assert list(Vec2(1, 2)) == [1.0, 2.0]
    assert Vec2(1.5, 2.5).as_tuple() == (1.5, 2.5)


def test_repr_is_compact():
    assert repr(Vec2(1, 2)) == "Vec2(1, 2)"
    assert repr(Vec2(1.5, 2)) == "Vec2(1.5, 2)"


def test_addition_rejects_other_types():
    with pytest.raises(TypeError):
        Vec2(1, 2) + 5  # type: ignore[operator]
