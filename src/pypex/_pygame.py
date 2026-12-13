# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Adaptador de Pygame.

Es la única capa que inicializa el subsistema multimedia, lee la cola de
eventos, mide el tiempo entre frames y presenta el frame. No conoce
las reglas del juego.
"""

from __future__ import annotations

from collections.abc import Sequence

import pygame

__all__ = ["Media"]


class Media:
    """Ventana, reloj y presentación de frames bajo control de ``px.run``."""

    def __init__(
        self, title: str, width: int, height: int, fps: int, fixed_dt: float | None = None
    ) -> None:
        self._title = title
        self._fixed_dt = fixed_dt
        self._width = width
        self._height = height
        self._fps = fps
        self._surface: pygame.Surface | None = None
        self._clock: pygame.time.Clock | None = None

    @property
    def surface(self) -> pygame.Surface:
        if self._surface is None:
            raise RuntimeError("La ventana no está abierta.")
        return self._surface

    def open(self) -> pygame.Surface:
        """Inicializa Pygame y abre la ventana."""
        pygame.init()
        self._surface = pygame.display.set_mode((self._width, self._height))
        pygame.display.set_caption(self._title)
        self._clock = pygame.time.Clock()
        return self._surface

    def poll_events(self) -> list[pygame.event.Event]:
        """Vacía la cola de eventos del frame actual."""
        return list(pygame.event.get())

    def window_closed(self, events: Sequence[pygame.event.Event]) -> bool:
        """Indica si el sistema pidió cerrar la ventana."""
        return any(event.type == pygame.QUIT for event in events)

    def tick(self) -> float:
        """Limita los FPS y devuelve los segundos transcurridos."""
        if self._clock is None:
            raise RuntimeError("El reloj no está disponible antes de abrir la ventana.")
        if self._fixed_dt is not None:
            return self._fixed_dt  # sin esperar: sin pantalla, tan rápido como se pueda
        return self._clock.tick(self._fps) / 1000.0

    def present(self) -> None:
        """Muestra en pantalla lo dibujado en este frame."""
        pygame.display.flip()

    def close(self) -> None:
        """Libera los subsistemas de Pygame."""
        self._surface = None
        self._clock = None
        pygame.quit()
