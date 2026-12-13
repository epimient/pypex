"""PyPex — Build worlds with Python.

Motor 2D al estilo de LÖVE: escribe ``load()``, ``update(dt)`` y ``draw()``
como funciones normales y llama a ``px.run()``::

    import pypex as px

    def draw():
        px.graphics.print("¡Hola, mundo!", 10, 10)

    px.run("Hola", 640, 480)
"""

from . import audio, graphics, keyboard, mouse, tilemap
from .core import quit, run
from .rect import Rect

__all__ = ["Rect", "audio", "graphics", "keyboard", "mouse", "quit", "run", "tilemap"]

__version__ = "0.0.0"
