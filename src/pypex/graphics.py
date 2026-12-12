"""Servicio de dibujo por instancia, inspirado en ``love.graphics``.

``game.graphics`` dibuja sobre el frame actual con coordenadas lógicas en
píxeles. El juego nunca presenta el frame ni toca la ventana: eso pertenece a
``Game``. Los colores usan el rango 0.0–1.0, como en LÖVE.

Los recursos se cargan con ``new_sprite`` y ``new_font`` desde rutas relativas
a la raíz del proyecto, igual que ``love.graphics.newImage`` y
``love.graphics.newFont``. Carga los recursos en ``start``, no en ``draw``.
"""

from __future__ import annotations

import os
from pathlib import Path

import pygame

__all__ = ["Font", "Graphics", "Sprite"]

_RGB = tuple[float, float, float]
_RGBA = tuple[float, float, float, float]
Color = _RGB | _RGBA
PathLike = str | os.PathLike[str]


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


class Sprite:
    """Imagen cargada, creada con ``graphics.new_sprite``.

    No se construye directamente: la carga y la resolución de rutas pertenecen
    a ``Graphics``, para que el error incluya la raíz del proyecto.
    """

    def __init__(self, surface: pygame.Surface, path: Path) -> None:
        self._surface = surface
        self._path = path

    @property
    def path(self) -> Path:
        """Ruta resuelta desde la que se cargó la imagen."""
        return self._path

    @property
    def width(self) -> int:
        return self._surface.get_width()

    @property
    def height(self) -> int:
        return self._surface.get_height()

    def __repr__(self) -> str:
        return f"Sprite({str(self._path)!r}, {self.width}x{self.height})"


class Font:
    """Fuente cargada, creada con ``graphics.new_font``."""

    def __init__(self, font: pygame.font.Font, size: int, path: Path | None) -> None:
        self._font = font
        self._size = size
        self._path = path

    @property
    def size(self) -> int:
        return self._size

    @property
    def path(self) -> Path | None:
        """Ruta de la fuente, o ``None`` si es la fuente por defecto."""
        return self._path

    def measure(self, text: str) -> tuple[int, int]:
        """Ancho y alto que ocuparía ``text`` con esta fuente, en píxeles."""
        if not isinstance(text, str):
            raise TypeError("measure espera texto.")
        return self._font.size(text)

    def __repr__(self) -> str:
        origen = str(self._path) if self._path is not None else "por defecto"
        return f"Font({origen!r}, {self._size})"


class Graphics:
    """Dibujo de formas, sprites y texto sobre el lienzo de la ventana."""

    DEFAULT_FONT_SIZE = 16

    def __init__(self, surface: pygame.Surface, root: PathLike = ".") -> None:
        if not isinstance(surface, pygame.Surface):
            raise TypeError("Graphics necesita una superficie de Pygame.")
        self._surface = surface
        self._root = Path(root).expanduser().resolve()
        self._color: tuple[int, int, int, int] = (255, 255, 255, 255)
        self._font: Font | None = None

    @property
    def size(self) -> tuple[int, int]:
        """Ancho y alto del lienzo en píxeles lógicos."""
        return self._surface.get_size()

    @property
    def root(self) -> Path:
        """Raíz desde la que se resuelven las rutas relativas de recursos."""
        return self._root

    def set_color(self, red: float, green: float, blue: float, alpha: float = 1.0) -> None:
        """Fija el color con el que se dibujan las formas y el texto siguientes."""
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

    def new_sprite(self, path: PathLike) -> Sprite:
        """Carga una imagen desde una ruta relativa a la raíz del proyecto.

        Equivale a ``love.graphics.newImage``. Una ruta absoluta se usa tal
        cual. Si el archivo no existe, el error muestra la ruta pedida y la
        raíz resuelta.
        """
        resolved = self._resolve(path)
        if not resolved.is_file():
            raise FileNotFoundError(
                f"No se encontró la imagen {str(path)!r} bajo la raíz "
                f"{str(self._root)!r} (ruta resuelta: {str(resolved)!r})."
            )
        try:
            image = pygame.image.load(str(resolved))
        except pygame.error as error:
            raise ValueError(
                f"No se pudo cargar la imagen {str(path)!r} desde "
                f"{str(resolved)!r}: {error}"
            ) from error
        return Sprite(image, resolved)

    def draw(self, sprite: Sprite, x: float, y: float) -> None:
        """Dibuja un sprite con su esquina superior izquierda en ``(x, y)``."""
        if not isinstance(sprite, Sprite):
            raise TypeError(
                f"draw espera un Sprite creado con new_sprite, recibió "
                f"{type(sprite).__name__}."
            )
        self._surface.blit(sprite._surface, (round(x), round(y)))

    def new_font(self, path: PathLike | None = None, size: int = DEFAULT_FONT_SIZE) -> Font:
        """Carga una fuente TrueType o usa la fuente por defecto de Pygame.

        Equivale a ``love.graphics.newFont``. ``path=None`` usa la fuente
        incluida por Pygame, sin archivos externos.
        """
        if isinstance(size, bool) or not isinstance(size, int):
            raise TypeError(f"size debe ser un entero, no {type(size).__name__}.")
        if size <= 0:
            raise ValueError(f"size debe ser positivo; se recibió {size}.")

        # Es idempotente y permite usar Graphics fuera del bucle de Game.
        pygame.font.init()

        if path is None:
            return Font(pygame.font.Font(None, size), size, None)

        resolved = self._resolve(path)
        if not resolved.is_file():
            raise FileNotFoundError(
                f"No se encontró la fuente {str(path)!r} bajo la raíz "
                f"{str(self._root)!r} (ruta resuelta: {str(resolved)!r})."
            )
        try:
            font = pygame.font.Font(str(resolved), size)
        except (pygame.error, OSError) as error:
            raise ValueError(
                f"No se pudo cargar la fuente {str(path)!r} desde "
                f"{str(resolved)!r}: {error}"
            ) from error
        return Font(font, size, resolved)

    def set_font(self, font: Font) -> None:
        """Fija la fuente que usará ``print``."""
        if not isinstance(font, Font):
            raise TypeError(
                f"set_font espera un Font creado con new_font, recibió "
                f"{type(font).__name__}."
            )
        self._font = font

    def print(self, text: str, x: float, y: float) -> None:
        """Dibuja texto con la fuente y el color activos."""
        if not isinstance(text, str):
            raise TypeError("print espera texto.")
        font = self._font if self._font is not None else self._default_font()
        image = font._font.render(text, True, self._color[:3])
        if self._color[3] < 255:
            image.set_alpha(self._color[3])
        self._surface.blit(image, (round(x), round(y)))

    def _default_font(self) -> Font:
        if self._font is None:
            self._font = self.new_font(None, self.DEFAULT_FONT_SIZE)
        return self._font

    def _resolve(self, path: PathLike) -> Path:
        if isinstance(path, bool) or not isinstance(path, (str, os.PathLike)):
            raise TypeError(
                f"Una ruta de recurso debe ser texto o Path, no {type(path).__name__}."
            )
        candidate = Path(path).expanduser()
        if candidate.is_absolute():
            return candidate
        return (self._root / candidate).resolve()
