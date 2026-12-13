# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Caja de rendimiento de ``pypex run --stats`` (desde 0.4, D-037).

Se dibuja encima del juego, sin cámara y sin tocar el color, la fuente ni las
transformaciones de ``px.graphics``.
"""

from __future__ import annotations

import pygame

from . import graphics

PERIOD = 1.0  # segundos entre actualizaciones del texto


class Stats:
    def __init__(self) -> None:
        self._started: float | None = None
        self._frames = 0
        self._update = 0.0
        self._draw = 0.0
        self._worst = 0.0
        self.text = "midiendo…"
        self._font: pygame.font.Font | None = None
        self._image: pygame.Surface | None = None

    def add(self, update: float, draw: float, now: float) -> None:
        """Suma un fotograma: segundos de ``update`` y de ``draw``, y la hora actual."""
        if self._started is None:
            self._started = now
        self._frames += 1
        self._update += update
        self._draw += draw
        self._worst = max(self._worst, update + draw)
        elapsed = now - self._started
        if elapsed >= PERIOD:
            frames = self._frames
            self.text = (
                f"{frames / elapsed:.0f} FPS · update {self._update / frames * 1000:.1f} ms"
                f" · draw {self._draw / frames * 1000:.1f} ms"
                f" · peor {self._worst * 1000:.1f} ms"
            )
            self._image = None
            self._started, self._frames = now, 0
            self._update = self._draw = self._worst = 0.0

    def draw(self, surface: pygame.Surface) -> None:
        if self._image is None:
            font = self._font = self._font or graphics._default_font(18)
            text = font.render(self.text, True, (255, 255, 255))
            box = pygame.Surface((text.get_width() + 8, text.get_height() + 6), pygame.SRCALPHA)
            box.fill((0, 0, 0, 170))
            box.blit(text, (4, 3))
            self._image = box
        surface.blit(self._image, (4, 4))
