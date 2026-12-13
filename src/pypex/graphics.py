"""Dibujo y carga de recursos, al estilo de ``love.graphics``.

Se usa como módulo: ``px.graphics.rectangle("fill", 10, 10, 50, 20)``.
Las funciones solo funcionan mientras ``px.run()`` está en marcha; carga los
recursos en ``load()`` y dibuja en ``draw()``. Los colores usan el rango
0.0–1.0, como en LÖVE.
"""

from __future__ import annotations

import os
from pathlib import Path

import pygame

__all__ = [
    "Font",
    "Sprite",
    "clear",
    "draw",
    "get_height",
    "get_surface",
    "get_width",
    "new_font",
    "new_sprite",
    "print",
    "rectangle",
    "set_background_color",
    "set_color",
    "set_font",
]

PathLike = str | os.PathLike[str]
DEFAULT_FONT_SIZE = 16

# Estado del módulo, como en LÖVE: una ventana por proceso.
_surface: pygame.Surface | None = None
_root: Path = Path.cwd()
_color: tuple[int, int, int, int] = (255, 255, 255, 255)
_background: tuple[int, int, int, int] = (0, 0, 0, 255)
_font: Font | None = None


class Sprite:
    """Imagen cargada con ``new_sprite``. Tiene ``width``, ``height`` y ``path``."""

    def __init__(self, surface: pygame.Surface, path: Path) -> None:
        self._surface = surface
        self.path = path
        self.width = surface.get_width()
        self.height = surface.get_height()

    def __repr__(self) -> str:
        return f"Sprite({str(self.path)!r}, {self.width}x{self.height})"


class Font:
    """Fuente cargada con ``new_font``."""

    def __init__(self, font: pygame.font.Font, size: int, path: Path | None) -> None:
        self._font = font
        self.size = size
        self.path = path

    def measure(self, text: str) -> tuple[int, int]:
        """Ancho y alto que ocuparía ``text`` con esta fuente, en píxeles."""
        return self._font.size(str(text))

    def __repr__(self) -> str:
        origin = str(self.path) if self.path is not None else "por defecto"
        return f"Font({origin!r}, {self.size})"


# --- Colores -----------------------------------------------------------------


def _channel(name: str, value: float) -> int:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"El canal {name!r} debe ser un número entre 0.0 y 1.0.")
    if not 0.0 <= value <= 1.0:
        raise ValueError(
            f"El canal {name!r} vale {value}; los colores usan el rango 0.0–1.0."
        )
    return round(value * 255)


def _rgba(r: float, g: float, b: float, a: float) -> tuple[int, int, int, int]:
    return (_channel("r", r), _channel("g", g), _channel("b", b), _channel("a", a))


def set_color(r: float, g: float, b: float, a: float = 1.0) -> None:
    """Color de las formas y el texto que se dibujen después."""
    global _color
    _color = _rgba(r, g, b, a)


def set_background_color(r: float, g: float, b: float) -> None:
    """Color con el que el motor limpia la pantalla antes de cada ``draw()``."""
    global _background
    _background = _rgba(r, g, b, 1.0)


# --- Dibujo ------------------------------------------------------------------


def _canvas() -> pygame.Surface:
    if _surface is None:
        raise RuntimeError(
            "px.graphics solo funciona con el juego en marcha: "
            "carga recursos en load() y dibuja en draw()."
        )
    return _surface


def get_width() -> int:
    """Ancho de la ventana en píxeles."""
    return _canvas().get_width()


def get_height() -> int:
    """Alto de la ventana en píxeles."""
    return _canvas().get_height()


def _visible_area() -> tuple[float, float, float, float]:
    """Zona visible ``(x, y, ancho, alto)`` en coordenadas de dibujo.

    Sirve para no dibujar lo que queda fuera de la pantalla.
    """
    canvas = _canvas()
    return (0.0, 0.0, float(canvas.get_width()), float(canvas.get_height()))


def get_surface() -> pygame.Surface:
    """Superficie de Pygame de la ventana, para casos avanzados.

    Dibuja en ella desde ``draw()``. No presentes el fotograma, no leas la cola
    de eventos ni cierres Pygame: eso es tarea del motor.
    """
    return _canvas()


def clear(r: float = 0.0, g: float = 0.0, b: float = 0.0) -> None:
    """Rellena toda la pantalla con un color (el motor ya limpia cada fotograma)."""
    _canvas().fill(_rgba(r, g, b, 1.0))


def rectangle(mode: str, x: float, y: float, width: float, height: float) -> None:
    """Rectángulo relleno (``"fill"``) o solo su contorno (``"line"``)."""
    if mode not in ("fill", "line"):
        raise ValueError(f"Modo desconocido: {mode!r}; usa 'fill' o 'line'.")
    rect = pygame.Rect(round(x), round(y), round(width), round(height))
    pygame.draw.rect(_canvas(), _color, rect, 0 if mode == "fill" else 1)


def draw(sprite: Sprite, x: float, y: float) -> None:
    """Dibuja un sprite con su esquina superior izquierda en ``(x, y)``."""
    if not isinstance(sprite, Sprite):
        raise TypeError(
            f"draw espera un Sprite creado con new_sprite, recibió "
            f"{type(sprite).__name__}."
        )
    _canvas().blit(sprite._surface, (round(x), round(y)))


def print(text: object, x: float, y: float) -> None:  # noqa: A001 - como love.graphics.print
    """Escribe texto con la fuente y el color actuales."""
    canvas = _canvas()
    font = _font if _font is not None else set_font(new_font())
    image = font._font.render(str(text), True, _color[:3])
    if _color[3] < 255:
        image.set_alpha(_color[3])
    canvas.blit(image, (round(x), round(y)))


# --- Recursos ----------------------------------------------------------------


def _resolve(path: PathLike) -> Path:
    if isinstance(path, bool) or not isinstance(path, (str, os.PathLike)):
        raise TypeError(
            f"Una ruta de recurso debe ser texto o Path, no {type(path).__name__}."
        )
    candidate = Path(path).expanduser()
    return candidate if candidate.is_absolute() else (_root / candidate).resolve()


def _require_file(kind: str, path: PathLike) -> Path:
    _canvas()
    resolved = _resolve(path)
    if not resolved.is_file():
        raise FileNotFoundError(
            f"No se encontró {kind} {str(path)!r} en la carpeta del juego "
            f"{str(_root)!r} (ruta resuelta: {str(resolved)!r})."
        )
    return resolved


def new_sprite(path: PathLike) -> Sprite:
    """Carga una imagen relativa a la carpeta del juego (``love.graphics.newImage``)."""
    resolved = _require_file("la imagen", path)
    try:
        image = pygame.image.load(str(resolved))
    except pygame.error as error:
        raise ValueError(f"No se pudo cargar la imagen {str(path)!r}: {error}") from error
    return Sprite(image, resolved)


def new_font(path: PathLike | None = None, size: int = DEFAULT_FONT_SIZE) -> Font:
    """Carga una fuente TrueType; sin ruta usa la fuente incluida en Pygame."""
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError(f"size debe ser un entero, no {type(size).__name__}.")
    if size <= 0:
        raise ValueError(f"size debe ser positivo; se recibió {size}.")
    if path is None:
        _canvas()
        return Font(pygame.font.Font(None, size), size, None)
    resolved = _require_file("la fuente", path)
    try:
        font = pygame.font.Font(str(resolved), size)
    except (pygame.error, OSError) as error:
        raise ValueError(f"No se pudo cargar la fuente {str(path)!r}: {error}") from error
    return Font(font, size, resolved)


def set_font(font: Font) -> Font:
    """Fuente que usará ``print``."""
    global _font
    if not isinstance(font, Font):
        raise TypeError(
            f"set_font espera un Font creado con new_font, recibió {type(font).__name__}."
        )
    _font = font
    return font


# --- Enlace con el motor -----------------------------------------------------


def _open(surface: pygame.Surface, root: Path) -> None:
    global _surface, _root, _color, _background, _font
    _surface, _root = surface, root
    _color, _background, _font = (255, 255, 255, 255), (0, 0, 0, 255), None


def _begin_frame() -> None:
    _canvas().fill(_background)


def _close() -> None:
    global _surface, _font
    _surface, _font = None, None
