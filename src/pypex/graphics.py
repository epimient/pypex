# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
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

from . import _hints
from .particles import ParticleSystem

__all__ = [
    "Font",
    "Quad",
    "Sprite",
    "circle",
    "clear",
    "draw",
    "get_height",
    "get_surface",
    "get_width",
    "line",
    "new_font",
    "new_particle_system",
    "new_quad",
    "new_sprite",
    "origin",
    "pop",
    "print",
    "printf",
    "push",
    "rectangle",
    "set_background_color",
    "set_color",
    "set_font",
    "translate",
]

PathLike = str | os.PathLike[str]
DEFAULT_FONT_SIZE = 16
# Fuente por defecto incluida en PyPex (D-042, OFL-1.1). Se escala como la
# antigua fuente por defecto de Pygame (``Font(None, size)``) para que el texto
# ocupe casi el mismo ancho.
_DEFAULT_FONT_FILE = Path(__file__).resolve().parent / "fonts" / "NotoSans-Bold.ttf"
_DEFAULT_FONT_SCALE = 0.6875

# Estado del módulo, como en LÖVE: una ventana por proceso.
_surface: pygame.Surface | None = None
_root: Path = Path.cwd()
_color: tuple[int, int, int, int] = (255, 255, 255, 255)
_background: tuple[int, int, int, int] = (0, 0, 0, 255)
_font: Font | None = None
# Desplazamiento de lo que se dibuja (la "cámara") y pila de push/pop.
_offset: tuple[float, float] = (0.0, 0.0)
_stack: list[tuple[float, float]] = []


class Sprite:
    """Imagen cargada con ``new_sprite``. Tiene ``width``, ``height`` y ``path``."""

    def __init__(self, surface: pygame.Surface, path: Path) -> None:
        self._surface = surface
        self.path = path
        self.width = surface.get_width()
        self.height = surface.get_height()
        # Recortes y versiones volteadas ya preparados, para no repetirlos
        # en cada fotograma.
        self._cache: dict[tuple[int, int, int, int, bool], pygame.Surface] = {}

    def _image(self, quad: Quad | None, flip_x: bool) -> pygame.Surface:
        if quad is None and not flip_x:
            return self._surface
        area = (0, 0, self.width, self.height) if quad is None else quad._area
        key = (*area, flip_x)
        image = self._cache.get(key)
        if image is None:
            x, y, width, height = area
            if x + width > self.width or y + height > self.height:
                raise ValueError(
                    f"El recorte {quad!r} se sale de la imagen "
                    f"{self.path.name} de {self.width}x{self.height}."
                )
            image = self._surface.subsurface(area)
            if flip_x:
                image = pygame.transform.flip(image, True, False)
            self._cache[key] = image
        return image

    def __repr__(self) -> str:
        return f"Sprite({str(self.path)!r}, {self.width}x{self.height})"


class Quad:
    """Recorte rectangular de una imagen, creado con ``new_quad``.

    Sirve para dibujar un solo fotograma de una hoja de animación.
    """

    def __init__(self, x: int, y: int, width: int, height: int) -> None:
        self.x, self.y, self.width, self.height = x, y, width, height
        self._area = (x, y, width, height)

    def __repr__(self) -> str:
        return f"Quad({self.x}, {self.y}, {self.width}, {self.height})"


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


# --- Cámara: translate, push, pop y origin, como en LÖVE ----------------------


def translate(dx: float, dy: float) -> None:
    """Desplaza todo lo que se dibuje después.

    Para una cámara que sigue al jugador: ``translate(-camera_x, 0)``. El
    desplazamiento se acumula y vuelve a cero al empezar cada fotograma.
    """
    global _offset
    for name, value in (("dx", dx), ("dy", dy)):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"{name} debe ser un número, no {type(value).__name__}.")
    _canvas()
    _offset = (_offset[0] + dx, _offset[1] + dy)


def push() -> None:
    """Guarda el desplazamiento actual; ``pop()`` lo recupera."""
    _canvas()
    _stack.append(_offset)


def pop() -> None:
    """Recupera el desplazamiento guardado por el último ``push()``."""
    global _offset
    _canvas()
    if not _stack:
        raise RuntimeError("pop() sin un push() antes: cada pop necesita su push.")
    _offset = _stack.pop()


def origin() -> None:
    """Quita todo desplazamiento: se vuelve a dibujar en coordenadas de pantalla."""
    global _offset
    _canvas()
    _offset = (0.0, 0.0)


def _px(x: float, y: float) -> tuple[int, int]:
    """Posición en pantalla, ya desplazada y redondeada al píxel."""
    return round(x + _offset[0]), round(y + _offset[1])


def _visible_area() -> tuple[float, float, float, float]:
    """Zona visible ``(x, y, ancho, alto)`` en coordenadas de dibujo.

    Tiene en cuenta ``translate``; sirve para no dibujar lo que queda fuera.
    """
    canvas = _canvas()
    return (-_offset[0], -_offset[1], float(canvas.get_width()), float(canvas.get_height()))


def get_surface() -> pygame.Surface:
    """Superficie de Pygame de la ventana, para casos avanzados.

    Dibuja en ella desde ``draw()``. No presentes el fotograma, no leas la cola
    de eventos ni cierres Pygame: eso es tarea del motor.
    """
    return _canvas()


def clear(r: float = 0.0, g: float = 0.0, b: float = 0.0) -> None:
    """Rellena toda la pantalla con un color (el motor ya limpia cada fotograma)."""
    _canvas().fill(_rgba(r, g, b, 1.0))


def _check_mode(mode: str) -> int:
    """Grosor de Pygame para un modo: 0 rellena, 1 solo contorno."""
    if mode not in ("fill", "line"):
        raise ValueError(f"Modo desconocido: {mode!r}; usa 'fill' o 'line'.")
    return 0 if mode == "fill" else 1


def _shape(bounds: pygame.Rect, paint) -> None:
    """Dibuja una forma con ``paint(superficie, dx, dy)``.

    Con color opaco pinta directamente. Con color semitransparente pinta en una
    capa del tamaño de ``bounds`` y la mezcla con lo de debajo.
    """
    if _color[3] == 255:
        paint(_canvas(), 0, 0)
        return
    if bounds.width <= 0 or bounds.height <= 0:
        return
    layer = pygame.Surface(bounds.size, pygame.SRCALPHA)
    paint(layer, -bounds.x, -bounds.y)
    _canvas().blit(layer, bounds.topleft)


def rectangle(mode: str, x: float, y: float, width: float, height: float) -> None:
    """Rectángulo relleno (``"fill"``) o solo su contorno (``"line"``)."""
    border = _check_mode(mode)
    rect = pygame.Rect(_px(x, y), (round(width), round(height)))
    _shape(rect, lambda surface, dx, dy: pygame.draw.rect(surface, _color, rect.move(dx, dy), border))


def circle(mode: str, x: float, y: float, radius: float) -> None:
    """Círculo relleno (``"fill"``) o su contorno (``"line"``) con centro en ``(x, y)``."""
    border = _check_mode(mode)
    if isinstance(radius, bool) or not isinstance(radius, (int, float)):
        raise TypeError(f"radius debe ser un número, no {type(radius).__name__}.")
    if radius <= 0:
        raise ValueError(f"radius debe ser positivo; se recibió {radius}.")
    cx, cy = _px(x, y)
    r = round(radius)
    bounds = pygame.Rect(cx - r, cy - r, 2 * r + 1, 2 * r + 1)
    _shape(bounds, lambda surface, dx, dy: pygame.draw.circle(surface, _color, (cx + dx, cy + dy), r, border))


def line(x1: float, y1: float, x2: float, y2: float) -> None:
    """Línea de un píxel de grosor de ``(x1, y1)`` a ``(x2, y2)``."""
    start, end = _px(x1, y1), _px(x2, y2)
    left, top = min(start[0], end[0]), min(start[1], end[1])
    bounds = pygame.Rect(left, top, abs(end[0] - start[0]) + 1, abs(end[1] - start[1]) + 1)
    _shape(bounds, lambda surface, dx, dy: pygame.draw.line(
        surface, _color, (start[0] + dx, start[1] + dy), (end[0] + dx, end[1] + dy)))


def new_quad(x: int, y: int, width: int, height: int) -> Quad:
    """Recorte de una imagen (``love.graphics.newQuad``): un fotograma de una hoja.

    ``(x, y)`` es la esquina superior izquierda del recorte dentro de la imagen.
    Para una hoja de fotogramas iguales puestos en fila::

        frames = [px.graphics.new_quad(i * 24, 0, 24, 32) for i in range(6)]
    """
    for name, value in (("x", x), ("y", y), ("width", width), ("height", height)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} debe ser un entero, no {type(value).__name__}.")
    if x < 0 or y < 0:
        raise ValueError(f"Un recorte empieza dentro de la imagen; se recibió x={x}, y={y}.")
    if width <= 0 or height <= 0:
        raise ValueError(f"Un recorte necesita ancho y alto positivos; se recibió {width}x{height}.")
    return Quad(x, y, width, height)


def draw(
    drawable: Sprite | ParticleSystem,
    x: float = 0,
    y: float = 0,
    *,
    quad: Quad | None = None,
    flip_x: bool = False,
) -> None:
    """Dibuja un sprite con su esquina superior izquierda en ``(x, y)``.

    ``quad`` dibuja solo ese recorte (un fotograma). ``flip_x=True`` lo dibuja
    volteado en horizontal, en el mismo sitio: sirve para mirar a la izquierda.
    También dibuja un sistema de partículas; ``(x, y)`` lo desplaza.
    """
    if isinstance(drawable, ParticleSystem):
        if quad is not None or flip_x:
            raise TypeError("quad y flip_x solo sirven para sprites, no para partículas.")
        canvas = _canvas()
        drawable._render(canvas, lambda px_, py_: _px(px_ + x, py_ + y))
        return
    sprite = drawable
    if not isinstance(sprite, Sprite):
        raise TypeError(
            f"draw espera un Sprite creado con new_sprite o un sistema de partículas, "
            f"recibió {type(sprite).__name__}."
        )
    if quad is not None and not isinstance(quad, Quad):
        raise TypeError(f"quad debe crearse con new_quad, no ser {type(quad).__name__}.")
    _canvas().blit(sprite._image(quad, bool(flip_x)), _px(x, y))


def new_particle_system(**settings) -> ParticleSystem:
    """Sistema de partículas (``love.graphics.newParticleSystem``), más sencillo.

    Ajustes, todos opcionales; los rangos aceptan un número o ``(mín, máx)``:

    - ``colors``: lista de colores ``(r, g, b)`` o ``(r, g, b, a)``; cada
      partícula toma uno al azar.
    - ``life``: segundos que dura cada partícula. ``speed``: píxeles por
      segundo. ``direction``: grados (0 derecha, 90 abajo). ``size``: lado en
      píxeles. ``gravity``: px/s² hacia abajo. ``limit``: máximo de
      partículas vivas.
    """
    return ParticleSystem(**settings)


def print(text: object, x: float, y: float) -> None:  # noqa: A001 - como love.graphics.print
    """Escribe texto con la fuente y el color actuales."""
    canvas = _canvas()
    font = _font if _font is not None else set_font(new_font())
    image = font._font.render(str(text), True, _color[:3])
    if _color[3] < 255:
        image.set_alpha(_color[3])
    canvas.blit(image, _px(x, y))


def printf(text: object, x: float, y: float, width: float, align: str = "left") -> None:
    """Texto dentro de un ancho, como ``love.graphics.printf``.

    Parte las líneas por palabras para que no pasen de ``width`` píxeles (y
    también en cada ``\n``), y las alinea con ``align``: ``"left"``,
    ``"center"`` o ``"right"``. Sirve para centrar el texto de un botón::

        px.graphics.printf("Jugar", button.x, button.y + 10, button.width, "center")
    """
    if align not in ("left", "center", "right"):
        raise ValueError(f"align desconocido: {align!r}; usa 'left', 'center' o 'right'.")
    if isinstance(width, bool) or not isinstance(width, (int, float)) or width <= 0:
        raise ValueError(f"width debe ser un número positivo; se recibió {width!r}.")
    _canvas()
    font = _font if _font is not None else set_font(new_font())
    line_height = font._font.get_linesize()
    for i, line in enumerate(_wrap(font, str(text), width)):
        line_width, _ = font.measure(line)
        if align == "center":
            offset = (width - line_width) / 2
        elif align == "right":
            offset = width - line_width
        else:
            offset = 0
        print(line, x + offset, y + i * line_height)


def _wrap(font: Font, text: str, width: float) -> list[str]:
    """Líneas de ``text`` que caben en ``width``; una palabra más larga queda sola."""
    lines: list[str] = []
    for paragraph in text.split("\n"):
        current = ""
        for word in paragraph.split(" "):
            candidate = word if not current else f"{current} {word}"
            if current and font.measure(candidate)[0] > width:
                lines.append(current)
                current = word
            else:
                current = candidate
        lines.append(current)
    return lines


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
            + _hints.did_you_mean(_root, path)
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
    """Carga una fuente TrueType; sin ruta usa la incluida en PyPex (Noto Sans Bold)."""
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError(f"size debe ser un entero, no {type(size).__name__}.")
    if size <= 0:
        raise ValueError(f"size debe ser positivo; se recibió {size}.")
    if path is None:
        _canvas()
        return Font(_default_font(size), size, None)
    resolved = _require_file("la fuente", path)
    try:
        font = pygame.font.Font(str(resolved), size)
    except (pygame.error, OSError) as error:
        raise ValueError(f"No se pudo cargar la fuente {str(path)!r}: {error}") from error
    return Font(font, size, resolved)


def _default_font(size: int) -> pygame.font.Font:
    """La fuente incluida, al tamaño equivalente al de la antigua por defecto."""
    return pygame.font.Font(str(_DEFAULT_FONT_FILE), max(1, round(size * _DEFAULT_FONT_SCALE)))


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
    global _surface, _root, _color, _background, _font, _offset
    _surface, _root = surface, root
    _color, _background, _font = (255, 255, 255, 255), (0, 0, 0, 255), None
    _offset = (0.0, 0.0)
    _stack.clear()


def _reset_transform() -> None:
    global _offset
    _offset = (0.0, 0.0)
    _stack.clear()


def _begin_frame() -> None:
    _reset_transform()  # como en LÖVE, cada fotograma empieza sin desplazamiento
    _canvas().fill(_background)


def _close() -> None:
    global _surface, _font, _offset
    _surface, _font, _offset = None, None, (0.0, 0.0)
    _stack.clear()
