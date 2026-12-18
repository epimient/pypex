# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Ruido suave para mundos generados (desde 0.10, D-070).

::

    for y in range(rows):
        for x in range(columns):
            if px.math.noise(x * 0.1, y * 0.1) > 0.6:
                walls.add((x, y))

Para lo demás (raíces, senos, ángulos, azar), el ``math`` y el ``random``
de Python.
"""

from __future__ import annotations

__all__ = ["noise"]


def _permutation() -> list[int]:
    """Los números de 0 a 255 barajados siempre igual, repetidos dos veces."""
    table = list(range(256))
    seed = 20261217
    for i in range(255, 0, -1):  # Fisher-Yates con un generador congruencial propio: igual en todo Python
        seed = (seed * 1103515245 + 12345) % 2147483648
        j = seed % (i + 1)
        table[i], table[j] = table[j], table[i]
    return table * 2


_P = _permutation()


def _floor(value: float) -> int:
    whole = int(value)
    return whole - 1 if value < whole else whole


def _fade(t: float) -> float:
    return t * t * t * (t * (t * 6 - 15) + 10)


def _grad3(hash_: int, x: float, y: float, z: float) -> float:
    h = hash_ & 15
    u = x if h < 8 else y
    v = y if h < 4 else (x if h in (12, 14) else z)
    return (u if h & 1 == 0 else -u) + (v if h & 2 == 0 else -v)


def _grad2(hash_: int, x: float, y: float) -> float:
    h = hash_ & 7
    u, v = (x, y) if h < 4 else (y, x)
    return (u if h & 1 == 0 else -u) + (2 * v if h & 2 == 0 else -2 * v)


def _noise2(x: float, y: float) -> float:
    xi, yi = _floor(x), _floor(y)
    x, y = x - xi, y - yi
    xi, yi = xi & 255, yi & 255
    u, v = _fade(x), _fade(y)
    p = _P
    a, b = p[xi] + yi, p[xi + 1] + yi
    top = _grad2(p[a], x, y) + u * (_grad2(p[b], x - 1, y) - _grad2(p[a], x, y))
    bottom = _grad2(p[a + 1], x, y - 1) + u * (_grad2(p[b + 1], x - 1, y - 1) - _grad2(p[a + 1], x, y - 1))
    return (top + v * (bottom - top)) * 0.66  # de unos -1 a 1 (medido con 200 000 puntos)


def _noise3(x: float, y: float, z: float) -> float:
    xi, yi, zi = _floor(x), _floor(y), _floor(z)
    x, y, z = x - xi, y - yi, z - zi
    xi, yi, zi = xi & 255, yi & 255, zi & 255
    u, v, w = _fade(x), _fade(y), _fade(z)
    p = _P
    a = p[xi] + yi
    aa, ab = p[a] + zi, p[a + 1] + zi
    b = p[xi + 1] + yi
    ba, bb = p[b] + zi, p[b + 1] + zi

    def lerp(t: float, low: float, high: float) -> float:
        return low + t * (high - low)

    return lerp(w,
                lerp(v, lerp(u, _grad3(p[aa], x, y, z), _grad3(p[ba], x - 1, y, z)),
                     lerp(u, _grad3(p[ab], x, y - 1, z), _grad3(p[bb], x - 1, y - 1, z))),
                lerp(v, lerp(u, _grad3(p[aa + 1], x, y, z - 1), _grad3(p[ba + 1], x - 1, y, z - 1)),
                     lerp(u, _grad3(p[ab + 1], x, y - 1, z - 1), _grad3(p[bb + 1], x - 1, y - 1, z - 1))))


def _coordinate(name: str, value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} debe ser un número, no {type(value).__name__}.")
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(f"{name} debe ser un número finito; se recibió {value}.")
    return float(value)


def noise(x: float, y: float | None = None, z: float | None = None) -> float:
    """Ruido de Perlin de 0 a 1 en 1, 2 o 3 dimensiones, como ``love.math.noise``.

    Dos puntos cercanos dan valores parecidos y el mismo punto da siempre el
    mismo valor. Multiplica las coordenadas por menos de 1 (``x * 0.05``)
    para formas grandes y suaves, y por más para detalle. Para otro mundo,
    suma un número a las coordenadas: no hay semilla.
    """
    x = _coordinate("x", x)
    if z is not None and y is None:
        raise TypeError("noise con z necesita también y: noise(x, y, z).")
    if z is not None:
        value = _noise3(x, _coordinate("y", y), _coordinate("z", z))
    else:
        # En 1D, una línea a media celda: en y entera el ruido pierde la mitad de sus direcciones.
        value = _noise2(x, 0.5 if y is None else _coordinate("y", y))
    return min(1.0, max(0.0, value * 0.5 + 0.5))
