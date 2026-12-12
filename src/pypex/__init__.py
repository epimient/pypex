"""PyPex — Build worlds with Python.

Prototipo 0.0: ciclo de ejecución, escenas, entidades, entrada por acciones y
un servicio de dibujo mínimo. La API pública es provisional hasta cerrar 0.1.
"""

from .core import Game
from .entity import Entity
from .graphics import Graphics
from .input import Input
from .scene import Scene
from .vector import Vec2

__all__ = ["Entity", "Game", "Graphics", "Input", "Scene", "Vec2"]

__version__ = "0.0.0"
