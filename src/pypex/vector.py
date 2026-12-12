"""Vector 2D mutable para posiciones en píxeles lógicos.

El origen ``(0, 0)`` está en la esquina superior izquierda y el eje ``y``
crece hacia abajo, igual que en Pygame. Los componentes se guardan como
``float`` para permitir movimiento suave; el dibujo redondea a píxeles.
"""

from __future__ import annotations

from collections.abc import Iterator

__all__ = ["Vec2"]

Number = int | float


class Vec2:
    """Par ``(x, y)`` mutable con operaciones aritméticas básicas."""

    __slots__ = ("x", "y")

    def __init__(self, x: Number = 0, y: Number = 0) -> None:
        self.x = float(x)
        self.y = float(y)

    def copy(self) -> Vec2:
        """Devuelve una copia independiente."""
        return Vec2(self.x, self.y)

    def as_tuple(self) -> tuple[float, float]:
        """Devuelve ``(x, y)`` como tupla de ``float``."""
        return (self.x, self.y)

    def __add__(self, other: object) -> Vec2:
        if not isinstance(other, Vec2):
            return NotImplemented
        return Vec2(self.x + other.x, self.y + other.y)

    def __sub__(self, other: object) -> Vec2:
        if not isinstance(other, Vec2):
            return NotImplemented
        return Vec2(self.x - other.x, self.y - other.y)

    def __mul__(self, factor: object) -> Vec2:
        if isinstance(factor, bool) or not isinstance(factor, (int, float)):
            return NotImplemented
        return Vec2(self.x * factor, self.y * factor)

    def __rmul__(self, factor: object) -> Vec2:
        return self.__mul__(factor)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Vec2):
            return self.x == other.x and self.y == other.y
        if isinstance(other, tuple) and len(other) == 2:
            return (self.x, self.y) == (float(other[0]), float(other[1]))
        return NotImplemented

    def __iter__(self) -> Iterator[float]:
        yield self.x
        yield self.y

    def __repr__(self) -> str:
        return f"Vec2({self.x:g}, {self.y:g})"
