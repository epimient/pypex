# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Partículas: chispas, humo y explosiones.

Un sistema guarda la configuración de un efecto (colores, velocidad, vida,
tamaño, dirección y gravedad) y las partículas vivas. Se crea con
``px.graphics.new_particle_system(...)`` en ``load()``::

    boom = px.graphics.new_particle_system(colors=[(1, 0.6, 0.1)], speed=(60, 180))

    boom.emit(30, x, y)      # lanza 30 partículas desde (x, y)
    boom.update(dt)          # en update: mueve y envejece
    px.graphics.draw(boom)   # en draw

Cada partícula es un cuadrado de color que se mueve en línea recta (o cae, con
``gravity``) y se desvanece hasta desaparecer al final de su vida.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence

import pygame

__all__ = ["ParticleSystem"]

Range = float | tuple[float, float]
ALPHA_STEPS = 16  # niveles de transparencia preparados para desvanecer


def _range(name: str, value: object, *, minimum: float, allow_equal: bool = True) -> tuple[float, float]:
    """Acepta un número o un par ``(mínimo, máximo)`` y lo devuelve como par."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        low = high = float(value)
    elif (
        isinstance(value, (tuple, list))
        and len(value) == 2
        and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in value)
    ):
        low, high = float(value[0]), float(value[1])
    else:
        raise TypeError(f"{name} debe ser un número o un par (mínimo, máximo); se recibió {value!r}.")
    if not (math.isfinite(low) and math.isfinite(high)):
        raise ValueError(f"{name} debe ser un número finito; se recibió {value!r}.")
    if low > high:
        raise ValueError(f"{name}: el mínimo ({low}) es mayor que el máximo ({high}).")
    if low < minimum or (not allow_equal and low <= minimum):
        raise ValueError(f"{name} debe ser {'mayor' if not allow_equal else 'mayor o igual'} que {minimum}; se recibió {value!r}.")
    return low, high


def _finite(name: str, value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} debe ser un número, no {type(value).__name__}.")
    if not math.isfinite(value):
        raise ValueError(f"{name} debe ser un número finito; se recibió {value}.")
    return float(value)


def _color(value: object) -> tuple[int, int, int, int]:
    if not isinstance(value, (tuple, list)) or len(value) not in (3, 4):
        raise TypeError(f"Cada color es (r, g, b) o (r, g, b, a) entre 0 y 1; se recibió {value!r}.")
    channels = list(value) + [1.0] * (4 - len(value))
    for channel in channels:
        if isinstance(channel, bool) or not isinstance(channel, (int, float)):
            raise TypeError(f"Los canales de color son números de 0 a 1; se recibió {value!r}.")
        if not 0 <= channel <= 1:
            raise ValueError(f"Los canales de color van de 0 a 1; se recibió {value!r}.")
    return tuple(round(c * 255) for c in channels)  # type: ignore[return-value]


class ParticleSystem:
    """Efecto de partículas creado con ``px.graphics.new_particle_system``."""

    def __init__(
        self,
        *,
        colors: Sequence[Sequence[float]] = ((1.0, 1.0, 1.0),),
        life: Range = (0.5, 1.0),
        speed: Range = (50.0, 100.0),
        direction: Range = (0.0, 360.0),
        size: Range = (2, 4),
        gravity: float = 0.0,
        limit: int = 1000,
    ) -> None:
        if isinstance(colors, (str, bytes)) or not isinstance(colors, Sequence) or not colors:
            raise TypeError("colors debe ser una lista con al menos un color, como [(1, 0.5, 0)].")
        self._colors = [_color(c) for c in colors]
        self._life = _range("life", life, minimum=0.0, allow_equal=False)
        self._speed = _range("speed", speed, minimum=0.0)
        self._direction = _range("direction", direction, minimum=-math.inf)
        low, high = _range("size", size, minimum=1.0)
        self._size = (round(low), round(high))
        self._gravity = _finite("gravity", gravity)
        if isinstance(limit, bool) or not isinstance(limit, int):
            raise TypeError(f"limit debe ser un entero, no {type(limit).__name__}.")
        if limit <= 0:
            raise ValueError(f"limit debe ser un entero positivo; se recibió {limit!r}.")
        self.limit = limit
        # Cada partícula: [x, y, vx, vy, edad, vida, color, tamaño].
        self._particles: list[list] = []
        self._squares: dict[tuple, pygame.Surface] = {}

    def emit(self, count: int, x: float, y: float) -> None:
        """Lanza ``count`` partículas desde ``(x, y)``.

        Si se supera ``limit``, las que no caben no se crean.
        """
        if isinstance(count, bool) or not isinstance(count, int):
            raise TypeError(f"count debe ser un entero, no {type(count).__name__}.")
        if count < 0:
            raise ValueError(f"count debe ser un entero no negativo; se recibió {count!r}.")
        x, y = _finite("x", x), _finite("y", y)
        count = min(count, self.limit - len(self._particles))
        for _ in range(count):
            angle = math.radians(random.uniform(*self._direction))
            speed = random.uniform(*self._speed)
            self._particles.append([
                x, y,
                math.cos(angle) * speed, math.sin(angle) * speed,  # 90° es hacia abajo
                0.0, random.uniform(*self._life),
                random.choice(self._colors), random.randint(*self._size),
            ])

    def update(self, dt: float) -> None:
        """Mueve y envejece las partículas; quita las que terminaron su vida."""
        if _finite("dt", dt) < 0:
            raise ValueError(f"dt no puede ser negativo; se recibió {dt!r}.")
        alive = []
        for p in self._particles:
            p[4] += dt
            if p[4] >= p[5]:
                continue
            p[3] += self._gravity * dt
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            alive.append(p)
        self._particles = alive

    def count(self) -> int:
        """Partículas vivas."""
        return len(self._particles)

    def clear(self) -> None:
        """Quita todas las partículas."""
        self._particles = []

    def _square(self, size: int, color: tuple[int, int, int, int], step: int) -> pygame.Surface:
        """Cuadrado de un color y nivel de transparencia, preparado una vez."""
        key = (size, color, step)
        square = self._squares.get(key)
        if square is None:
            square = pygame.Surface((size, size))
            square.fill(color[:3])
            square.set_alpha(round(color[3] * step / ALPHA_STEPS))
            self._squares[key] = square
        return square

    def _render(
        self,
        blit: Callable[[pygame.Surface, tuple[int, int]], None],
        place: Callable[[float, float], tuple[int, int]],
        scale: int = 1,
    ) -> None:
        for x, y, _vx, _vy, age, life, color, size in self._particles:
            # Se desvanece: de opaco a transparente a lo largo de su vida.
            step = max(1, math.ceil((1 - age / life) * ALPHA_STEPS))
            px, py = place(x - size / 2, y - size / 2)
            blit(self._square(size * scale, color, step), (px, py))

    def __repr__(self) -> str:
        return f"ParticleSystem({len(self._particles)} vivas, límite {self.limit})"
