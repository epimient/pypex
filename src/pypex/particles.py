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

Desde 0.15 (D-086) puede cambiar de tamaño (``end_size``) y de color
(``end_color``) a lo largo de su vida, girar (``spin``) y frenarse
(``damping``), y el sistema puede lanzar partículas sin parar (``rate``) desde
el punto que marca ``set_position``::

    humo = px.graphics.new_particle_system(rate=40, speed=(10, 30), direction=(250, 290),
                                           size=3, end_size=10, end_color=(0.3, 0.3, 0.3))
    humo.set_position(chimenea_x, chimenea_y)   # update(dt) ya lo emite
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence

import pygame

__all__ = ["ParticleSystem"]

Range = float | tuple[float, float]
ALPHA_STEPS = 16  # niveles de transparencia preparados para desvanecer
ANGLE_STEP = 15  # grados entre los giros preparados de cada cuadrado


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
        end_size: Range | None = None,
        end_color: Sequence[float] | None = None,
        spin: Range = 0.0,
        damping: float = 0.0,
        rate: float = 0.0,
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
        self._end_size = None if end_size is None else _range("end_size", end_size, minimum=1.0)
        self._end_color = None if end_color is None else _color(end_color)
        self._spin = _range("spin", spin, minimum=-math.inf)
        self._damping = _finite("damping", damping)
        if self._damping < 0:
            raise ValueError(f"damping no puede ser negativo; se recibió {damping!r}.")
        self.set_rate(rate)
        self._position = (0.0, 0.0)
        self._pending = 0.0  # fracción de partícula que rate aún no ha lanzado
        # Cada partícula: [x, y, vx, vy, edad, vida, color, tamaño, tamaño final, ángulo, giro].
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
        self._spawn(count, _finite("x", x), _finite("y", y))

    def _spawn(self, count: int, x: float, y: float) -> None:
        count = min(count, self.limit - len(self._particles))
        spins = self._spin != (0.0, 0.0)  # sin giro, como antes de 0.15: todas derechas
        for _ in range(count):
            angle = math.radians(random.uniform(*self._direction))
            size = random.randint(*self._size)
            speed = random.uniform(*self._speed)
            self._particles.append([
                x, y,
                math.cos(angle) * speed, math.sin(angle) * speed,  # 90° es hacia abajo
                0.0, random.uniform(*self._life),
                random.choice(self._colors), size,
                size if self._end_size is None else random.uniform(*self._end_size),
                random.uniform(0, 90) if spins else 0.0, random.uniform(*self._spin),
            ])

    def update(self, dt: float) -> None:
        """Mueve y envejece las partículas; quita las que terminaron su vida.

        Con ``rate``, lanza después las que tocan desde ``set_position``.
        """
        if _finite("dt", dt) < 0:
            raise ValueError(f"dt no puede ser negativo; se recibió {dt!r}.")
        brake = 1 / (1 + self._damping * dt)  # como el damping de LÖVE: estable con cualquier dt
        alive = []
        for p in self._particles:
            p[4] += dt
            if p[4] >= p[5]:
                continue
            p[3] += self._gravity * dt
            if brake != 1:
                p[2] *= brake
                p[3] *= brake
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            p[9] += p[10] * dt
            alive.append(p)
        self._particles = alive
        if self._rate:
            self._pending += self._rate * dt
            count = int(self._pending)
            self._pending -= count
            self._spawn(count, *self._position)

    def set_position(self, x: float, y: float) -> None:
        """Desde dónde lanza ``rate`` sus partículas (desde 0.15)."""
        self._position = (_finite("x", x), _finite("y", y))

    def get_position(self) -> tuple[float, float]:
        """El punto de ``set_position``; ``(0, 0)`` si no se ha llamado (desde 0.15)."""
        return self._position

    def set_rate(self, rate: float) -> None:
        """Partículas por segundo que lanza ``update``; 0 deja de lanzar (desde 0.15)."""
        if _finite("rate", rate) < 0:
            raise ValueError(f"rate no puede ser negativo; se recibió {rate!r}.")
        self._rate = float(rate)
        if not rate:
            self._pending = 0.0

    def get_rate(self) -> float:
        """Partículas por segundo de ``rate`` (desde 0.15)."""
        return self._rate

    def count(self) -> int:
        """Partículas vivas."""
        return len(self._particles)

    def clear(self) -> None:
        """Quita todas las partículas."""
        self._particles = []

    def _square(self, size: int, color: tuple[int, int, int, int], step: int, turn: int = 0) -> pygame.Surface:
        """Cuadrado de un color, nivel de transparencia y giro, preparado una vez."""
        key = (size, color, step, turn)
        square = self._squares.get(key)
        if square is None:
            if turn:
                square = pygame.Surface((size, size), pygame.SRCALPHA)
                square.fill((*color[:3], round(color[3] * step / ALPHA_STEPS)))
                square = pygame.transform.rotate(square, turn)
            else:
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
        end = self._end_color
        for x, y, _vx, _vy, age, life, color, size, end_size, angle, _spin in self._particles:
            # Se desvanece: de opaco a transparente a lo largo de su vida.
            step = max(1, math.ceil((1 - age / life) * ALPHA_STEPS))
            if size != end_size:
                size = max(1, round(size + (end_size - size) * age / life))
            if end is not None:
                # Por niveles, como la transparencia: así los cuadrados preparados no crecen sin fin.
                t = 1 - step / ALPHA_STEPS
                color = tuple(round(a + (b - a) * t) for a, b in zip(color, end))
            turn = round(angle / ANGLE_STEP) * ANGLE_STEP % 90  # un cuadrado girado 90° es el mismo
            if turn:
                square = self._square(size * scale, color, step, turn)
                px, py = place(x, y)
                blit(square, (px - square.get_width() // 2, py - square.get_height() // 2))
            else:
                px, py = place(x - size / 2, y - size / 2)
                blit(self._square(size * scale, color, step), (px, py))

    def __repr__(self) -> str:
        return f"ParticleSystem({len(self._particles)} vivas, límite {self.limit})"
