"""Entidades: objetos con posición y callbacks de ciclo de vida.

Una entidad no abre ventanas ni lee eventos. Consulta la escena y el juego a
los que está incorporada mediante ``entity.scene`` y ``entity.game``.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .vector import Vec2

if TYPE_CHECKING:
    from .core import Game
    from .scene import Scene

__all__ = ["Entity"]


class Entity:
    """Objeto con posición lógica y tres callbacks opcionales."""

    def __init__(self, x: float = 0, y: float = 0) -> None:
        self.position = Vec2(x, y)
        self._scene: Scene | None = None
        self._game: Game | None = None
        # Escena que ya reclama esta entidad, aunque todavía no esté activa.
        self._owner: Scene | None = None

    @property
    def scene(self) -> Scene | None:
        """Escena activa que contiene la entidad, o ``None``."""
        return self._scene

    @property
    def game(self) -> Game | None:
        """Juego en ejecución al que pertenece la entidad, o ``None``."""
        return self._game

    # Callbacks del juego. El motor los llama; la clase base no hace nada.
    def start(self) -> None:
        """Se llama una vez al incorporarse a una escena activa."""

    def update(self, dt: float) -> None:
        """Se llama cada frame después de ``Scene.update``."""

    def draw(self) -> None:
        """Se llama cada frame después de ``Scene.draw``."""

    # Enlaces internos del motor.
    def _attach(self, scene: Scene) -> None:
        self._scene = scene
        self._game = scene.game

    def _detach(self) -> None:
        self._scene = None
        self._game = None

    def __repr__(self) -> str:
        return f"{type(self).__name__}(x={self.position.x:g}, y={self.position.y:g})"
