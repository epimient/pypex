"""Escenas: contenedoras de entidades con una única escena activa.

Las altas y bajas de entidades se solicitan durante los callbacks y se
aplican en un punto fijo del frame. Nunca se modifica la colección mientras
se itera sobre ella.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .entity import Entity

if TYPE_CHECKING:
    from .core import Game

__all__ = ["Scene"]


class Scene:
    """Grupo de entidades con callbacks de entrada, actualización y dibujo."""

    def __init__(self) -> None:
        self._entities: list[Entity] = []
        self._pending_add: list[Entity] = []
        self._pending_remove: list[Entity] = []
        self._game: Game | None = None

    @property
    def entities(self) -> tuple[Entity, ...]:
        """Entidades incorporadas, en orden de incorporación (solo lectura)."""
        return tuple(self._entities)

    @property
    def game(self) -> Game | None:
        """Juego que posee la escena mientras está activa, o ``None``."""
        return self._game

    # Callbacks del juego. El motor los llama.
    def start(self) -> None:
        """Se llama una vez al entrar en la escena. Puede añadir entidades."""

    def update(self, dt: float) -> None:
        """Se llama antes de actualizar sus entidades."""

    def draw(self) -> None:
        """Se llama antes de dibujar sus entidades."""

    def stop(self) -> None:
        """Se llama al salir de la escena, antes de desvincular sus entidades."""

    def add(self, entity: Entity) -> None:
        """Solicita incorporar una entidad.

        La incorporación se aplica al final de ``start`` o de ``update``,
        según el punto del frame en que se solicite.
        """
        if not isinstance(entity, Entity):
            raise TypeError(
                f"Scene.add espera una Entity, recibió {type(entity).__name__}."
            )
        if entity._owner is not None:
            raise ValueError(
                f"{entity!r} ya pertenece a una escena; retírala antes de añadirla a otra."
            )
        entity._owner = self
        self._pending_add.append(entity)

    def remove(self, entity: Entity) -> None:
        """Solicita retirar una entidad.

        Si la entidad aún no se había incorporado, la solicitud se cancela.
        Si ya estaba incorporada, deja de dibujarse en este frame y se
        desvincula al terminar la actualización.
        """
        if not isinstance(entity, Entity):
            raise TypeError(
                f"Scene.remove espera una Entity, recibió {type(entity).__name__}."
            )
        if entity in self._pending_add:
            self._pending_add.remove(entity)
            entity._owner = None
            return
        if entity._owner is not self:
            raise ValueError(f"{entity!r} no pertenece a esta escena.")
        if entity not in self._pending_remove:
            self._pending_remove.append(entity)

    # Puntos internos del frame.
    def _entities_to_update(self) -> tuple[Entity, ...]:
        """Entidades que corresponden a este frame, sin las que se retiran."""
        return tuple(
            entity
            for entity in self._entities
            if entity not in self._pending_remove
        )

    def _flush_pending(self) -> None:
        """Aplica bajas y después altas; una alta puede solicitar otra alta."""
        while self._pending_remove or self._pending_add:
            if self._pending_remove:
                entity = self._pending_remove.pop(0)
                if entity in self._entities:
                    self._entities.remove(entity)
                    entity._detach()
                entity._owner = None
            else:
                entity = self._pending_add.pop(0)
                if entity._owner is not self:
                    continue
                self._entities.append(entity)
                if self._game is not None:
                    entity._attach(self)
                    entity.start()

    def _activate(self, game: Game) -> None:
        self._game = game

    def _attach_existing(self) -> None:
        """Reengancha y reinicia las entidades que ya tenía la escena."""
        for entity in self._entities:
            entity._attach(self)
            entity.start()

    def _deactivate(self) -> None:
        # Un callback puede fallar antes de que se apliquen las altas y bajas.
        # Las altas pendientes no forman parte de la escena que se reactiva.
        for entity in self._pending_add:
            if entity._owner is self:
                entity._owner = None
        self._pending_add.clear()
        self._pending_remove.clear()
        for entity in self._entities:
            entity._detach()
        self._game = None
