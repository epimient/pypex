"""Servicio de dibujo por instancia, inspirado en ``love.graphics``.

``game.graphics`` dibuja sobre el frame actual con coordenadas lógicas en
píxeles. El juego nunca presenta el frame ni toca la ventana: eso pertenece a
``Game``. Los colores usan el rango 0.0–1.0, como en LÖVE.
"""

from __future__ import annotations

import pygame

__all__ = ["Graphics"]

_RGB = tuple[float, float, float]
_RGBA = tuple[float, float, float, float]
Color = _RGB | _RGBA


def _channel(name: str, value: float) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"El canal {name!r} debe ser un número entre 0.0 y 1.0.")
    if not 0.0 <= value <= 1.0:
        raise ValueError(
            f"El canal {name!r} vale {value}; los colores usan el rango 0.0–1.0."
        )
    return round(value * 255)


def _to_color(color: Color) -> tuple[int, int, int, int]:
    if not isinstance(color, tuple) or len(color) not in (3, 4):
        raise TypeError("Un color es una tupla (r, g, b) o (r, g, b, a).")
    red, green, blue = color[:3]
    alpha = color[3] if len(color) == 4 else 1.0
    return (
        _channel("r", red),
        _channel("g", green),
        _channel("b", blue),
        _channel("a", alpha),
    )


class Graphics:
    """Dibujo de formas y limpieza del lienzo de la ventana."""

    def __init__(self, surface: pygame.Surface) -> None:
        if not isinstance(surface, pygame.Surface):
            raise TypeError("Graphics necesita una superficie de Pygame.")
        self._surface = surface
        self._color: tuple[int, int, int, int] = (255, 255, 255, 255)

    @property
    def size(self) -> tuple[int, int]:
        """Ancho y alto del lienzo en píxeles lógicos."""
        return self._surface.get_size()

    def set_color(self, red: float, green: float, blue: float, alpha: float = 1.0) -> None:
        """Fija el color con el que se dibujan las formas siguientes."""
        self._color = (
            _channel("r", red),
            _channel("g", green),
            _channel("b", blue),
            _channel("a", alpha),
        )

    def clear(self, color: Color | None = None) -> None:
        """Limpia el lienzo; sin argumento usa negro."""
        self._surface.fill(_to_color(color) if color is not None else (0, 0, 0))

    def rectangle(
        self,
        mode: str,
        x: float,
        y: float,
        width: float,
        height: float,
    ) -> None:
        """Dibuja un rectángulo relleno (``"fill"``) o su contorno (``"line"``)."""
        if mode not in ("fill", "line"):
            raise ValueError(
                f"Modo de rectángulo desconocido: {mode!r}; usa 'fill' o 'line'."
            )
        rect = pygame.Rect(round(x), round(y), round(width), round(height))
        pygame.draw.rect(self._surface, self._color, rect, 0 if mode == "fill" else 1)
