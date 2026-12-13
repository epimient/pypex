# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Rectángulo alineado a los ejes para posiciones y colisiones.

Las coordenadas y los tamaños se expresan en píxeles lógicos y se guardan como
``float``. El origen ``(0, 0)`` está arriba a la izquierda y el eje ``y`` crece
hacia abajo. No se expone ``pygame.Rect`` en la API pública.
"""

from __future__ import annotations

Number = int | float

__all__ = ["Rect"]


def _coordinate(name: str, value: Number) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} debe ser un número, no {type(value).__name__}.")
    return float(value)


def _dimension(name: str, value: Number) -> float:
    number = _coordinate(name, value)
    if number < 0:
        raise ValueError(f"{name} no puede ser negativo; se recibió {value}.")
    return number


class Rect:
    """Rectángulo mutable con bordes y prueba de intersección AABB."""

    __slots__ = ("x", "y", "width", "height")

    def __init__(
        self,
        x: Number = 0,
        y: Number = 0,
        width: Number = 0,
        height: Number = 0,
    ) -> None:
        self.x = _coordinate("x", x)
        self.y = _coordinate("y", y)
        self.width = _dimension("width", width)
        self.height = _dimension("height", height)

    @property
    def left(self) -> float:
        return self.x

    @property
    def top(self) -> float:
        return self.y

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def bottom(self) -> float:
        return self.y + self.height

    def overlaps(self, other: Rect) -> bool:
        """Indica si dos rectángulos comparten área positiva.

        Dos rectángulos que solo comparten un borde no colisionan. Un
        rectángulo de ancho o alto cero nunca colisiona.
        """
        if not isinstance(other, Rect):
            raise TypeError(
                f"overlaps espera un Rect, recibió {type(other).__name__}."
            )
        if self.width <= 0 or self.height <= 0:
            return False
        if other.width <= 0 or other.height <= 0:
            return False
        return (
            self.x < other.right
            and self.right > other.x
            and self.y < other.bottom
            and self.bottom > other.y
        )

    def contains(self, x: float, y: float) -> bool:
        """Indica si el punto ``(x, y)`` está dentro, por ejemplo el puntero.

        Como en ``overlaps``, los bordes derecho e inferior no cuentan: un
        punto pertenece a un solo rectángulo de una rejilla.
        """
        for name, value in (("x", x), ("y", y)):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise TypeError(f"{name} debe ser un número, no {type(value).__name__}.")
        return self.x <= x < self.right and self.y <= y < self.bottom

    def copy(self) -> Rect:
        """Devuelve una copia independiente."""
        return Rect(self.x, self.y, self.width, self.height)

    def as_tuple(self) -> tuple[float, float, float, float]:
        """Devuelve ``(x, y, width, height)`` como tupla de ``float``."""
        return (self.x, self.y, self.width, self.height)

    def __eq__(self, other: object) -> bool:
        if isinstance(other, Rect):
            return self.as_tuple() == other.as_tuple()
        if isinstance(other, tuple) and len(other) == 4:
            return self.as_tuple() == tuple(float(value) for value in other)
        return NotImplemented

    def __repr__(self) -> str:
        return (
            f"Rect({self.x:g}, {self.y:g}, "
            f"{self.width:g}, {self.height:g})"
        )
