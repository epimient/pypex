# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""PyPex — Build worlds with Python.

Motor 2D sencillo: escribe ``load()``, ``update(dt)`` y ``draw()``
como funciones normales y llama a ``px.run()``::

    import pypex as px

    def draw():
        px.graphics.print("¡Hola, mundo!", 10, 10)

    px.run("Hola", 640, 480)
"""

import os

# El saludo de pygame-ce ensucia la salida de «pypex run» y de los juegos; las
# versiones se consultan con «pypex version» (desde 0.4).
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

from . import (  # noqa: E402
    audio, gamepad, graphics, input, keyboard, math, mouse, physics, save, scene, system, tilemap, timer,
    window,
)
from .core import quit, run  # noqa: E402
from .rect import Rect  # noqa: E402

__all__ = [
    "Rect", "audio", "gamepad", "graphics", "input", "keyboard", "math", "mouse", "physics", "quit", "run", "save",
    "scene", "system", "tilemap", "timer", "window",
]

__version__ = "0.15.0"
