# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Tiempo del juego (desde 0.6, D-052), como ``love.timer``.

::

    def draw():
        px.graphics.print(f"FPS: {px.timer.get_fps()}", 10, 10)
        if int(px.timer.get_time() * 2) % 2:   # parpadea dos veces por segundo
            px.graphics.print("Pulsa Espacio", 200, 300)

El tiempo es la suma de los ``dt`` que recibe ``update``: con
``pypex run --headless`` avanza exactamente 1/60 s por fotograma, así que el
juego se comporta igual en cada ejecución.
"""

from __future__ import annotations

from collections import deque

__all__ = ["get_delta", "get_fps", "get_time"]

_running = False
_time = 0.0
_delta = 0.0
_window: deque[float] = deque()  # dt del último segundo, para los FPS
_window_sum = 0.0


def _require(name: str) -> None:
    if not _running:
        raise RuntimeError(
            f"px.timer.{name} solo funciona con el juego en marcha: llámalo en load() o después."
        )


def get_time() -> float:
    """Segundos de juego desde que empezó ``px.run`` (la suma de los ``dt``)."""
    _require("get_time")
    return _time


def get_delta() -> float:
    """El ``dt`` del fotograma actual, el mismo que recibe ``update``; 0 en ``load``."""
    _require("get_delta")
    return _delta


def get_fps() -> int:
    """Fotogramas por segundo, medidos en el último segundo; 0 antes del primero."""
    _require("get_fps")
    if not _window or _window_sum <= 0:
        return 0
    return round(len(_window) / _window_sum)


def _tick(dt: float) -> None:
    global _time, _delta, _window_sum
    _time += dt
    _delta = dt
    _window.append(dt)
    _window_sum += dt
    while len(_window) > 1 and _window_sum - _window[0] >= 1.0:
        _window_sum -= _window.popleft()


def _open() -> None:
    global _running, _time, _delta, _window_sum
    _running, _time, _delta, _window_sum = True, 0.0, 0.0, 0.0
    _window.clear()


def _close() -> None:
    global _running
    _running = False
