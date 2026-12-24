# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Dibujo y carga de recursos.

Se usa como módulo: ``px.graphics.rectangle("fill", 10, 10, 50, 20)``.
Las funciones solo funcionan mientras ``px.run()`` está en marcha; carga los
recursos en ``load()`` y dibuja en ``draw()``. Los colores usan el rango
0.0–1.0.
"""

from __future__ import annotations

import math
import os
from collections.abc import Sequence
from pathlib import Path

import pygame

from . import _hints
from .particles import ParticleSystem

__all__ = [
    "Canvas",
    "Font",
    "Quad",
    "Sprite",
    "arc",
    "circle",
    "clear",
    "draw",
    "ellipse",
    "get_blend_mode",
    "get_canvas",
    "get_height",
    "get_line_width",
    "get_surface",
    "get_width",
    "inverse_transform_point",
    "line",
    "new_canvas",
    "new_font",
    "new_particle_system",
    "new_quad",
    "new_sprite",
    "origin",
    "points",
    "polygon",
    "pop",
    "print",
    "printf",
    "push",
    "rectangle",
    "rotate",
    "scale",
    "set_background_color",
    "set_blend_mode",
    "set_canvas",
    "set_color",
    "set_font",
    "set_line_width",
    "set_scissor",
    "transform_point",
    "translate",
]

PathLike = str | os.PathLike[str]
DEFAULT_FONT_SIZE = 16
# Fuente por defecto incluida en PyPex (D-042, OFL-1.1). Se escala como la
# antigua fuente por defecto de Pygame (``Font(None, size)``) para que el texto
# ocupe casi el mismo ancho.
_DEFAULT_FONT_FILE = Path(__file__).resolve().parent / "fonts" / "NotoSans-Bold.ttf"
_DEFAULT_FONT_SCALE = 0.6875

# Estado del módulo: una ventana por proceso.
_surface: pygame.Surface | None = None
_root: Path = Path.cwd()
_color: tuple[int, int, int, int] = (255, 255, 255, 255)
_background: tuple[int, int, int, int] = (0, 0, 0, 255)
_font: Font | None = None
# Transformación de lo que se dibuja (la "cámara") y pila de push/pop: un punto
# (x, y) va a (a·x + c·y + e, b·x + d·y + f) en píxeles del juego. Hasta 0.9
# solo desplazaba; desde 0.10 (D-066) también gira y escala.
_IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
_tf: tuple[float, float, float, float, float, float] = _IDENTITY
_stack: list[tuple[float, float, float, float, float, float]] = []
# Desde 0.7 (D-057): grosor de las líneas, modo de mezcla y recorte; los dos
# últimos se anulan al empezar cada fotograma.
_line_width = 1
_blend = "alpha"
_scissor: pygame.Rect | None = None
# Desde 0.8 (D-062): la ventana mide el juego por _window_scale
# (px.window.set_scale). Las coordenadas del juego no cambian; al dibujar se
# multiplican por _scale, la escala de donde se dibuja: la ventana o, desde
# 0.10 (D-067), el canvas de set_canvas, que guarda la suya.
_scale = 1
_window_scale = 1
_target: Canvas | None = None
MAX_TINTS = 8  # colores que recuerda cada imagen: un color que cambia no llena la memoria
BLEND_MODES = ("alpha", "add", "multiply", "replace")


def _read_only(owner: str, name: str, advice: str) -> property:
    """Atributo que se puede leer pero no asignar, con un error que orienta (D-049)."""

    def getter(self):
        return getattr(self, "_" + name)

    def setter(self, value):
        raise AttributeError(f"{owner}.{name} es de solo lectura. {advice}")

    return property(getter, setter)


class Sprite:
    """Imagen cargada con ``new_sprite``. Tiene ``width``, ``height`` y ``path``."""

    _SCALE = "Para dibujarla de otro tamaño usa px.graphics.draw(..., scale_x=2)."
    width = _read_only("Sprite", "width", _SCALE)
    height = _read_only("Sprite", "height", _SCALE)
    path = _read_only("Sprite", "path", "Para otra imagen usa px.graphics.new_sprite.")

    def __init__(self, surface: pygame.Surface, path: Path) -> None:
        self._surface = surface
        self._path = path
        self._width = surface.get_width()
        self._height = surface.get_height()
        # Recortes y versiones volteadas ya preparados, para no repetirlos
        # en cada fotograma.
        self._cache: dict[tuple, pygame.Surface] = {}
        self._tints: dict[tuple, pygame.Surface] = {}  # los últimos MAX_TINTS, del más antiguo al más nuevo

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

    def _scaled(self, quad: Quad | None, flip_x: bool, scale: int) -> pygame.Surface:
        """La imagen ampliada a la escala de la ventana, preparada una vez."""
        image = self._image(quad, flip_x)
        if scale == 1:
            return image
        area = (0, 0, self.width, self.height) if quad is None else quad._area
        key = (*area, flip_x, scale)
        scaled = self._cache.get(key)
        if scaled is None:
            # Vecino más próximo: el pixel art se amplía con el píxel limpio.
            scaled = pygame.transform.scale_by(image, scale)
            self._cache[key] = scaled
        return scaled

    def _tinted(self, image: pygame.Surface, tint: tuple[int, int, int, int] | None) -> pygame.Surface:
        """``image``, que sale de ``_image`` o ``_scaled``, teñida; guarda los últimos colores."""
        if tint is None:
            return image
        key = (image, tint)
        tinted = self._tints.pop(key, None)
        if tinted is None:
            tinted = _tinted(image, tint)
            if len(self._tints) >= MAX_TINTS:
                del self._tints[next(iter(self._tints))]
        self._tints[key] = tinted
        return tinted

    def get_pixel(self, x: int, y: int) -> tuple[float, float, float, float]:
        """Color ``(r, g, b, a)``, de 0 a 1, del píxel ``(x, y)`` de la imagen (desde 0.10, D-068)."""
        for name, value in (("x", x), ("y", y)):
            if isinstance(value, bool) or not isinstance(value, int):
                raise TypeError(f"{name} debe ser un entero, no {type(value).__name__}.")
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError(f"El píxel ({x}, {y}) está fuera de la imagen de {self.width}x{self.height}.")
        k = self._density()
        color = self._surface.get_at((x * k, y * k))
        return tuple(channel / 255 for channel in color)

    def _density(self) -> int:
        """Píxeles de la superficie por píxel del juego: 1 en una imagen cargada."""
        return 1

    def __repr__(self) -> str:
        return f"Sprite({str(self.path)!r}, {self.width}x{self.height})"


class Canvas(Sprite):
    """Imagen en la que se dibuja, creada con ``new_canvas`` (desde 0.10, D-067).

    Se dibuja como un sprite con ``px.graphics.draw``. Tiene ``width`` y
    ``height`` en píxeles del juego, ``clear`` y ``get_pixel``.
    """

    def __init__(self, surface: pygame.Surface, width: int, height: int, density: int) -> None:
        super().__init__(surface, Path())
        self._width, self._height, self._k = width, height, density

    @property
    def path(self) -> None:
        return None

    def _density(self) -> int:
        return self._k

    def _image(self, quad: Quad | None, flip_x: bool) -> pygame.Surface:
        # Sin caché: lo que hay dibujado cambia.
        area = (0, 0, self.width, self.height) if quad is None else quad._area
        x, y, width, height = area
        if x + width > self.width or y + height > self.height:
            raise ValueError(f"El recorte {quad!r} se sale del canvas de {self.width}x{self.height}.")
        k = self._k
        image = self._surface.subsurface((x * k, y * k, width * k, height * k))
        return pygame.transform.flip(image, True, False) if flip_x else image

    def _scaled(self, quad: Quad | None, flip_x: bool, scale: int) -> pygame.Surface:
        image = self._image(quad, flip_x)
        if scale == self._k:
            return image
        return pygame.transform.scale_by(image, scale / self._k)

    def _tinted(self, image: pygame.Surface, tint: tuple[int, int, int, int] | None) -> pygame.Surface:
        return image if tint is None else _tinted(image, tint)  # sin caché, como _image

    def get_width(self) -> int:
        """Ancho en píxeles del juego."""
        return self.width

    def get_height(self) -> int:
        """Alto en píxeles del juego."""
        return self.height

    def clear(self, r: float = 0.0, g: float = 0.0, b: float = 0.0, a: float = 0.0) -> None:
        """Rellena todo el canvas de un color; sin argumentos, lo deja transparente."""
        self._surface.fill(_rgba(r, g, b, a))

    def __repr__(self) -> str:
        return f"Canvas({self.width}x{self.height})"


class Quad:
    """Recorte rectangular de una imagen, creado con ``new_quad``.

    Sirve para dibujar un solo fotograma de una hoja de animación.
    """

    _NEW = "Para otro recorte usa px.graphics.new_quad."
    x = _read_only("Quad", "x", _NEW)
    y = _read_only("Quad", "y", _NEW)
    width = _read_only("Quad", "width", _NEW)
    height = _read_only("Quad", "height", _NEW)

    def __init__(self, x: int, y: int, width: int, height: int) -> None:
        self._x, self._y, self._width, self._height = x, y, width, height
        self._area = (x, y, width, height)

    def __repr__(self) -> str:
        return f"Quad({self.x}, {self.y}, {self.width}, {self.height})"


class Font:
    """Fuente cargada con ``new_font``."""

    _NEW = "Para otro tamaño o archivo usa px.graphics.new_font."
    size = _read_only("Font", "size", _NEW)
    path = _read_only("Font", "path", _NEW)

    def __init__(self, font: pygame.font.Font, size: int, path: Path | None, build=None) -> None:
        self._font = font
        self._size = size
        self._path = path
        # Con la ventana ampliada, el texto se dibuja con la fuente a ese tamaño:
        # build(tamaño) la crea, y se guarda una por escala.
        self._build = build
        self._scaled: dict[int, pygame.font.Font] = {1: font}

    def _at(self, scale: int) -> pygame.font.Font:
        font = self._scaled.get(scale)
        if font is None:
            font = self._scaled[scale] = self._build(self._size * scale)
        return font

    def measure(self, text: str) -> tuple[int, int]:
        """Ancho y alto que ocuparía ``text`` con esta fuente, en píxeles."""
        width, height = self._at(_scale).size(str(text))
        return round(width / _scale), round(height / _scale)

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
    """Donde se dibuja ahora: la ventana o el canvas de ``set_canvas``."""
    if _surface is None:
        raise RuntimeError(
            "px.graphics solo funciona con el juego en marcha: "
            "carga recursos en load() y dibuja en draw()."
        )
    return _surface if _target is None else _target._surface


def _window() -> pygame.Surface:
    _canvas()
    return _surface


def get_width() -> int:
    """Ancho del juego en píxeles (el de la ventana sin ``px.window.set_scale``)."""
    return _window().get_width() // _window_scale


def get_height() -> int:
    """Alto del juego en píxeles (el de la ventana sin ``px.window.set_scale``)."""
    return _window().get_height() // _window_scale


def new_canvas(width: int, height: int) -> Canvas:
    """Una imagen transparente de ``width`` × ``height`` píxeles del juego para dibujar en ella (desde 0.10, D-067).

    Con ``set_canvas(canvas)`` lo que se dibuja va al canvas; después se
    dibuja como un sprite. Sirve para minimapas, luces, pantalla partida o
    para dibujar una vez algo que no cambia. Con ``px.window.set_scale`` se
    crea a la escala de la ventana de ese momento, para que el texto y las
    formas se vean nítidos.
    """
    for name, value in (("width", width), ("height", height)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} debe ser un entero, no {type(value).__name__}.")
        if value <= 0:
            raise ValueError(f"{name} debe ser positivo; se recibió {value}.")
    _canvas()
    k = _window_scale
    return Canvas(pygame.Surface((width * k, height * k), pygame.SRCALPHA), width, height, k)


def set_canvas(canvas: Canvas | None = None) -> None:
    """Dibuja en ``canvas`` a partir de ahora; sin argumento, otra vez en la pantalla (desde 0.10, D-067).

    La transformación (``translate``, ``rotate``, ``scale``) se conserva; el
    recorte de ``set_scissor`` se quita. Cada fotograma empieza dibujando en
    la pantalla.
    """
    global _target, _scale, _scissor
    if canvas is not None and not isinstance(canvas, Canvas):
        raise TypeError(f"set_canvas espera un Canvas creado con new_canvas, o nada; recibió {type(canvas).__name__}.")
    _canvas().set_clip(None)
    _target = canvas
    _scale = _window_scale if canvas is None else canvas._k
    _scissor = None
    _canvas().set_clip(None)


def get_canvas() -> Canvas | None:
    """El canvas donde se dibuja, o ``None`` si es la pantalla (desde 0.10, D-067)."""
    _canvas()
    return _target


# --- Cámara: translate, push, pop y origin ----------------------


def translate(dx: float, dy: float) -> None:
    """Desplaza todo lo que se dibuje después.

    Para una cámara que sigue al jugador: ``translate(-camera_x, 0)``. El
    desplazamiento se acumula y vuelve a cero al empezar cada fotograma.
    """
    global _tf
    dx, dy = _number("dx", dx), _number("dy", dy)
    _canvas()
    a, b, c, d, e, f = _tf
    _tf = (a, b, c, d, e + a * dx + c * dy, f + b * dx + d * dy)


def rotate(angle: float) -> None:
    """Gira todo lo que se dibuje después alrededor del punto (0, 0) actual (desde 0.10, D-066).

    En radianes, en el sentido de las agujas del reloj, como ``draw``. Para
    girar alrededor de un punto, ``translate`` hasta él, ``rotate`` y
    ``translate`` de vuelta. Se acumula y se anula al empezar cada fotograma.
    """
    global _tf
    angle = _number("angle", angle)
    _canvas()
    cos, sin = math.cos(angle), math.sin(angle)
    a, b, c, d, e, f = _tf
    _tf = (a * cos + c * sin, b * cos + d * sin, c * cos - a * sin, d * cos - b * sin, e, f)


def scale(sx: float, sy: float | None = None) -> None:
    """Amplía (o reduce, con menos de 1) todo lo que se dibuje después (desde 0.10, D-066).

    ``sy`` vale ``sx`` si no se da; un valor negativo voltea. Sirve para una
    cámara con zoom. Se acumula y se anula al empezar cada fotograma.
    """
    global _tf
    sx = _number("sx", sx)
    sy = sx if sy is None else _number("sy", sy)
    if sx == 0 or sy == 0:
        raise ValueError(f"La escala no puede ser 0 (lo dibujado desaparecería); se recibió {sx}, {sy}.")
    _canvas()
    a, b, c, d, e, f = _tf
    _tf = (a * sx, b * sx, c * sy, d * sy, e, f)


def push() -> None:
    """Guarda la transformación actual (desplazamiento, giro y escala); ``pop()`` la recupera."""
    _canvas()
    _stack.append(_tf)


def pop() -> None:
    """Recupera la transformación guardada por el último ``push()``."""
    global _tf
    _canvas()
    if not _stack:
        raise RuntimeError("pop() sin un push() antes: cada pop necesita su push.")
    _tf = _stack.pop()


def origin() -> None:
    """Quita toda transformación: se vuelve a dibujar en coordenadas de pantalla."""
    global _tf
    _canvas()
    _tf = _IDENTITY


def transform_point(x: float, y: float) -> tuple[float, float]:
    """Dónde cae en la pantalla del juego el punto ``(x, y)`` del dibujo (desde 0.10, D-066)."""
    x, y = _number("x", x), _number("y", y)
    _canvas()
    return _apply(x, y)


def inverse_transform_point(x: float, y: float) -> tuple[float, float]:
    """El punto del dibujo que se ve en ``(x, y)`` de la pantalla (desde 0.10, D-066).

    Sirve para saber qué hay bajo el ratón con una cámara que se desplaza,
    gira o hace zoom::

        world_x, world_y = px.graphics.inverse_transform_point(*px.mouse.get_position())
    """
    x, y = _number("x", x), _number("y", y)
    _canvas()
    a, b, c, d, e, f = _tf
    det = a * d - b * c
    x, y = x - e, y - f
    return (d * x - c * y) / det, (a * y - b * x) / det


def _apply(x: float, y: float) -> tuple[float, float]:
    """``(x, y)`` del dibujo en píxeles del juego, con la transformación actual."""
    a, b, c, d, e, f = _tf
    return a * x + c * y + e, b * x + d * y + f


def _px(x: float, y: float) -> tuple[int, int]:
    """Posición en la ventana, ya transformada, ampliada y redondeada al píxel."""
    try:
        gx, gy = _apply(x, y)
        return round(gx * _scale), round(gy * _scale)
    except (TypeError, ValueError, OverflowError):
        _numbers(x=x, y=y)  # explica en español cuál está mal; si ninguno, el error original
        raise


def _plain() -> bool:
    """``True`` si la transformación solo desplaza: se dibuja como hasta 0.9."""
    return _tf[:4] == (1.0, 0.0, 0.0, 1.0)


def _zoom() -> float:
    """Cuánto amplía la transformación (media geométrica): grosor de línea y tamaños."""
    a, b, c, d = _tf[:4]
    return math.sqrt(abs(a * d - b * c))


def _visible_area() -> tuple[float, float, float, float]:
    """Zona visible ``(x, y, ancho, alto)`` en coordenadas de dibujo.

    Tiene en cuenta la transformación; con giro, la caja que contiene lo
    visible. Sirve para no dibujar lo que queda fuera.
    """
    width, height = float(get_width()), float(get_height())
    if _plain():
        return (-_tf[4], -_tf[5], width, height)
    corners = [inverse_transform_point(x, y) for x, y in ((0, 0), (width, 0), (0, height), (width, height))]
    xs, ys = [p[0] for p in corners], [p[1] for p in corners]
    return (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))


def get_surface() -> pygame.Surface:
    """Superficie de Pygame de la ventana, para casos avanzados.

    Dibuja en ella desde ``draw()``. No presentes el fotograma, no leas la cola
    de eventos ni cierres Pygame: eso es tarea del motor. Con
    ``px.window.set_scale`` mide lo que la ventana, no lo que el juego.
    Es siempre la ventana, aunque se esté dibujando en un canvas.
    """
    return _window()


def clear(r: float | None = None, g: float | None = None, b: float | None = None) -> None:
    """Rellena toda la pantalla (el motor ya la limpia en cada fotograma).

    Sin argumentos usa el color de fondo de ``set_background_color``
    (desde 0.6, D-049); con ``r, g, b``, ese color.
    """
    given = [value is not None for value in (r, g, b)]
    if not any(given):
        _canvas().fill(_background)
        return
    if not all(given):
        raise TypeError("clear espera los tres canales (r, g, b) o ninguno, para el color de fondo.")
    _canvas().fill(_rgba(r, g, b, 1.0))


def _check_mode(mode: str) -> int:
    """Grosor de Pygame para un modo: 0 rellena, 1 solo contorno."""
    if not isinstance(mode, str):
        raise TypeError(f"El modo es texto, \"fill\" o \"line\"; se recibió {mode!r}.")
    if mode not in ("fill", "line"):
        raise ValueError(f"Modo desconocido: {mode!r}; usa 'fill' o 'line'.")
    return 0 if mode == "fill" else 1


def _shape(bounds: pygame.Rect, paint) -> None:
    """Dibuja una forma con ``paint(superficie, dx, dy)``.

    Con color opaco pinta directamente. Con color semitransparente pinta en una
    capa del tamaño de ``bounds`` y la mezcla con lo de debajo.
    """
    if _color[3] == 255 and _blend == "alpha":
        paint(_canvas(), 0, 0)
        return
    if _blend == "replace" and _target is not None:
        # En un canvas, Pygame ya copia el color con su transparencia: así se
        # abren agujeros (color con a = 0).
        paint(_canvas(), 0, 0)
        return
    if bounds.width <= 0 or bounds.height <= 0:
        return
    layer = pygame.Surface(bounds.size, pygame.SRCALPHA)
    paint(layer, -bounds.x, -bounds.y)
    _blit(layer, bounds.topleft)


def _premultiplied(image: pygame.Surface) -> pygame.Surface:
    """El color ya multiplicado por su transparencia; una imagen opaca ya lo está."""
    return image.premul_alpha() if image.get_flags() & pygame.SRCALPHA else image


def _blit(image: pygame.Surface, position: tuple[int, int]) -> None:
    """Pone ``image`` en la pantalla con el modo de mezcla actual."""
    canvas = _canvas()
    if _blend == "alpha":
        canvas.blit(image, position)
    elif _target is not None and _blend == "add":  # un canvas guarda también la transparencia
        canvas.blit(_premultiplied(image), position, special_flags=pygame.BLEND_RGBA_ADD)
    elif _target is not None and _blend == "replace":
        canvas.fill((0, 0, 0, 0), (position, image.get_size()))
        canvas.blit(image, position, special_flags=pygame.BLEND_RGBA_ADD)
    elif _blend == "add":
        # Suma el color ya multiplicado por su transparencia: lo transparente no suma nada.
        canvas.blit(_premultiplied(image), position, special_flags=pygame.BLEND_RGB_ADD)
    elif _blend == "multiply":
        # Lo transparente multiplica por blanco: no cambia lo de debajo.
        layer = pygame.Surface(image.get_size())
        layer.fill((255, 255, 255))
        layer.blit(image, (0, 0))
        canvas.blit(layer, position, special_flags=pygame.BLEND_RGB_MULT)
    else:  # replace: copia el color tal cual, sin mezclar con lo de debajo
        layer = pygame.Surface(image.get_size())
        layer.blit(image, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        canvas.blit(layer, position)


def _border(mode: str) -> int:
    """Grosor de Pygame para un modo: 0 rellena; si no, el de la línea en la ventana."""
    if not _check_mode(mode):
        return 0
    return max(1, round(_line_width * _scale * _zoom()))


def _positive(name: str, value: object) -> float:
    number = _number(name, value)
    if number <= 0:
        raise ValueError(f"{name} debe ser positivo; se recibió {value}.")
    return number


def _polygon_shape(points: list[tuple[int, int]], border: int, closed: bool = True) -> None:
    """Polígono (o línea abierta) ya en píxeles de la ventana."""
    margin = border // 2 + 1
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    bounds = pygame.Rect(min(xs) - margin, min(ys) - margin,
                         max(xs) - min(xs) + 2 * margin + 1, max(ys) - min(ys) + 2 * margin + 1)

    def paint(surface, dx, dy):
        moved = [(x + dx, y + dy) for x, y in points]
        if closed:
            pygame.draw.polygon(surface, _color, moved, border)
        else:
            pygame.draw.lines(surface, _color, False, moved, border)

    _shape(bounds, paint)


def _ellipse_points(x: float, y: float, rx: float, ry: float) -> list[tuple[int, int]]:
    """Contorno de una elipse como polígono, para dibujarla girada o deformada."""
    steps = max(16, min(256, round(max(rx, ry) * _zoom() * _scale)))
    return [_px(x + rx * math.cos(t), y + ry * math.sin(t))
            for t in (2 * math.pi * i / steps for i in range(steps))]


def rectangle(mode: str, x: float, y: float, width: float, height: float) -> None:
    """Rectángulo relleno (``"fill"``) o solo su contorno (``"line"``)."""
    border = _border(mode)
    try:
        if _plain():
            rect = pygame.Rect(_px(x, y), (round(width * _scale), round(height * _scale)))
        elif _tf[1] == 0 and _tf[2] == 0:  # escala sin giro: sigue siendo un rectángulo
            (x1, y1), (x2, y2) = _px(x, y), _px(x + width, y + height)
            rect = pygame.Rect(min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1))
        else:
            corners = [(x, y), (x + width, y), (x + width, y + height), (x, y + height)]
            _polygon_shape([_px(*corner) for corner in corners], border)
            return
    except (TypeError, ValueError, OverflowError):
        _numbers(x=x, y=y, width=width, height=height)
        raise
    _shape(rect, lambda surface, dx, dy: pygame.draw.rect(surface, _color, rect.move(dx, dy), border))


def circle(mode: str, x: float, y: float, radius: float) -> None:
    """Círculo relleno (``"fill"``) o su contorno (``"line"``) con centro en ``(x, y)``."""
    border = _border(mode)
    radius = _positive("radius", radius)
    a, b, c, d = _tf[:4]
    if not (math.isclose(a, d) and math.isclose(b, -c)):  # escala desigual: se ve como elipse
        _polygon_shape(_ellipse_points(x, y, radius, radius), border)
        return
    cx, cy = _px(x, y)
    r = round(radius * _scale * _zoom())
    bounds = pygame.Rect(cx - r, cy - r, 2 * r + 1, 2 * r + 1)
    _shape(bounds, lambda surface, dx, dy: pygame.draw.circle(surface, _color, (cx + dx, cy + dy), r, border))


def ellipse(mode: str, x: float, y: float, radius_x: float, radius_y: float) -> None:
    """Elipse rellena o su contorno, con centro en ``(x, y)`` (desde 0.10, D-065)."""
    border = _border(mode)
    rx, ry = _positive("radius_x", radius_x), _positive("radius_y", radius_y)
    x, y = _number("x", x), _number("y", y)  # una vez por elipse: no se nota
    if _tf[1] != 0 or _tf[2] != 0:  # girada: como polígono
        _polygon_shape(_ellipse_points(x, y, rx, ry), border)
        return
    (x1, y1), (x2, y2) = _px(x - rx, y - ry), _px(x + rx, y + ry)
    rect = pygame.Rect(min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1))
    _shape(rect.inflate(2, 2), lambda surface, dx, dy: pygame.draw.ellipse(surface, _color, rect.move(dx, dy), border))


def arc(mode: str, x: float, y: float, radius: float, start: float, end: float) -> None:
    """Trozo de círculo de ``start`` a ``end``, en radianes y en el sentido de las agujas del reloj (desde 0.10, D-065).

    Con ``"fill"`` es un quesito (barras de carga circulares, conos de
    visión); con ``"line"``, solo la curva. 0 es a la derecha y ``math.pi / 2``,
    abajo.
    """
    border = _border(mode)
    radius = _positive("radius", radius)
    start, end = _number("start", start), _number("end", end)
    x, y = _number("x", x), _number("y", y)
    if start == end:
        return
    steps = max(4, min(256, round(abs(end - start) * radius * _zoom() * _scale / 4)))
    curve = [_px(x + radius * math.cos(t), y + radius * math.sin(t))
             for t in (start + (end - start) * i / steps for i in range(steps + 1))]
    if border == 0:
        _polygon_shape([_px(x, y), *curve], 0)
    else:
        _polygon_shape(curve, border, closed=False)


def _vertices(name: str, vertices: object, minimum: int) -> list[tuple[float, float]]:
    """Puntos de una lista plana ``[x1, y1, x2, y2…]`` o de pares ``[(x1, y1)…]``."""
    if isinstance(vertices, (str, bytes)) or not isinstance(vertices, (list, tuple)):
        raise TypeError(f"{name} espera una lista de coordenadas, como [x1, y1, x2, y2, …]; se recibió {vertices!r}.")
    if vertices and all(isinstance(v, (list, tuple)) for v in vertices):
        if any(len(v) != 2 for v in vertices):
            raise ValueError(f"Cada punto de {name} es un par (x, y).")
        flat = [coordinate for point in vertices for coordinate in point]
    else:
        flat = list(vertices)
        if len(flat) % 2:
            raise ValueError(f"{name} necesita un número par de coordenadas (x e y de cada punto); se recibieron {len(flat)}.")
    points = [(_number("x", flat[i]), _number("y", flat[i + 1])) for i in range(0, len(flat), 2)]
    if len(points) < minimum:
        raise ValueError(f"{name} necesita al menos {minimum} punto{'s' if minimum > 1 else ''}; se recibieron {len(points)}.")
    return points


def polygon(mode: str, vertices: list) -> None:
    """Polígono relleno o su contorno (desde 0.10, D-065).

    ``vertices`` es una lista plana ``[x1, y1, x2, y2, x3, y3, …]`` o de pares
    ``[(x1, y1), (x2, y2), …]``, con al menos tres puntos.
    """
    border = _border(mode)
    _polygon_shape([_px(x, y) for x, y in _vertices("polygon", vertices, 3)], border)


def points(vertices: list) -> None:
    """Un píxel del color actual en cada punto (desde 0.10, D-065).

    Misma lista que ``polygon``; sirve para estrellas o lluvia. Cada punto
    mide un píxel del juego aunque haya ``scale``.
    """
    spots = [_px(x, y) for x, y in _vertices("points", vertices, 1)]
    size = _scale
    xs, ys = [p[0] for p in spots], [p[1] for p in spots]
    bounds = pygame.Rect(min(xs), min(ys), max(xs) - min(xs) + size, max(ys) - min(ys) + size)

    def paint(surface, dx, dy):
        for x, y in spots:
            surface.fill(_color, (x + dx, y + dy, size, size))

    _shape(bounds, paint)


def line(x1: float, y1: float, x2: float, y2: float) -> None:
    """Línea de ``(x1, y1)`` a ``(x2, y2)``, del grosor de ``set_line_width`` (1 por defecto)."""
    start, end = _px(x1, y1), _px(x2, y2)
    thickness = max(1, round(_line_width * _scale * _zoom()))
    margin = thickness // 2 + 1
    left, top = min(start[0], end[0]) - margin, min(start[1], end[1]) - margin
    bounds = pygame.Rect(left, top, abs(end[0] - start[0]) + 2 * margin + 1, abs(end[1] - start[1]) + 2 * margin + 1)
    _shape(bounds, lambda surface, dx, dy: pygame.draw.line(
        surface, _color, (start[0] + dx, start[1] + dy), (end[0] + dx, end[1] + dy), thickness))


def set_line_width(width: float) -> None:
    """Grosor en píxeles de ``line`` y de los contornos (``"line"``) de ``rectangle`` y ``circle``.

    Desde 0.7. Dura hasta que lo cambies; empieza en 1.
    """
    global _line_width
    value = _number("width", width)
    if value < 1:
        raise ValueError(f"El grosor de línea es de al menos 1 píxel; se recibió {width}.")
    _canvas()
    _line_width = round(value)


def get_line_width() -> int:
    """Grosor actual de las líneas, en píxeles (desde 0.7)."""
    _canvas()
    return _line_width


def set_blend_mode(mode: str) -> None:
    """Cómo se mezcla lo que dibujas con lo que ya hay (desde 0.7).

    ``"alpha"`` (normal), ``"add"`` (suma la luz: fuego, disparos, brillos),
    ``"multiply"`` (oscurece: sombras) o ``"replace"`` (copia sin mezclar).
    Afecta a imágenes, formas, texto y partículas, y vuelve a ``"alpha"`` al
    empezar cada fotograma.
    """
    global _blend
    if not isinstance(mode, str):
        raise TypeError(f"El modo de mezcla es texto, como \"add\"; se recibió {mode!r}.")
    if mode not in BLEND_MODES:
        raise ValueError(f"Modo de mezcla desconocido: {mode!r}; usa 'alpha', 'add', 'multiply' o 'replace'.")
    _canvas()
    _blend = mode


def get_blend_mode() -> str:
    """El modo de mezcla actual (desde 0.7)."""
    _canvas()
    return _blend


def set_scissor(x: float | None = None, y: float | None = None,
                width: float | None = None, height: float | None = None) -> None:
    """Dibuja solo dentro de un rectángulo de la pantalla; sin argumentos, en toda (desde 0.7).

    El rectángulo está en coordenadas de la pantalla, sin el desplazamiento de
    ``translate``. Sirve para paneles con desplazamiento y minimapas. Se quita
    al empezar cada fotograma.
    """
    global _scissor
    canvas = _canvas()
    values = (x, y, width, height)
    if all(v is None for v in values):
        _scissor = None
    elif any(v is None for v in values):
        raise TypeError("set_scissor espera x, y, width y height, o ningún argumento para quitar el recorte.")
    else:
        x, y, width, height = (_number(n, v) for n, v in zip(("x", "y", "width", "height"), values))
        if width < 0 or height < 0:
            raise ValueError(f"El recorte necesita ancho y alto no negativos; se recibió {width}x{height}.")
        _scissor = pygame.Rect(round(x * _scale), round(y * _scale), round(width * _scale), round(height * _scale))
    canvas.set_clip(_scissor)


def new_quad(x: int, y: int, width: int, height: int) -> Quad:
    """Recorte de una imagen: un fotograma de una hoja.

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
    angle: float = 0.0,
    scale_x: float = 1.0,
    scale_y: float | None = None,
    origin_x: float = 0.0,
    origin_y: float = 0.0,
    color: Sequence[float] | None = None,
    centered: bool = False,
) -> None:
    """Dibuja un sprite con su esquina superior izquierda en ``(x, y)``.

    ``quad`` dibuja solo ese recorte (un fotograma). ``flip_x=True`` lo dibuja
    volteado en horizontal, en el mismo sitio: sirve para mirar a la izquierda.

    Desde 0.6 (D-051): ``angle`` lo gira en
    radianes, en el sentido de las agujas del reloj; ``scale_x`` y ``scale_y``
    lo amplían (``scale_y`` vale ``scale_x`` si no se da; un valor negativo lo
    refleja); ``origin_x`` y ``origin_y`` son el punto de la imagen, en sus
    píxeles sin escalar, que queda en ``(x, y)`` y alrededor del que gira.

    Desde 0.11 (D-073): ``color``, ``(r, g, b)`` o ``(r, g, b, a)`` de 0 a 1,
    multiplica los colores de la imagen: tiñe lo blanco, y ``a`` la hace
    transparente. ``set_color`` no afecta a las imágenes.

    Desde 0.12 (D-074): ``centered=True`` pone en ``(x, y)`` el centro de la
    imagen, o del recorte, y gira alrededor de él.

    También dibuja un sistema de partículas; ``(x, y)`` lo desplaza.
    """
    tint = None if color is None else _tint(color)
    if not isinstance(centered, bool):
        raise TypeError(f"centered debe ser True o False, no {centered!r}.")
    if centered and (origin_x, origin_y) != (0.0, 0.0):
        raise TypeError("centered=True ya pone el origen en el centro: quita origin_x y origin_y.")
    transform = centered or (angle, scale_x, scale_y, origin_x, origin_y) != (0.0, 1.0, None, 0.0, 0.0)
    if isinstance(drawable, ParticleSystem):
        if quad is not None or flip_x or transform or tint:
            raise TypeError(
                "quad, flip_x, angle, scale_x, scale_y, origin_x, origin_y, color y centered solo sirven "
                "para sprites, no para partículas."
            )
        _canvas()
        size = _scale if _plain() else max(1, round(_scale * _zoom()))
        drawable._render(_blit, lambda px_, py_: _px(px_ + x, py_ + y), size)
        return
    sprite = drawable
    if not isinstance(sprite, Sprite):
        raise TypeError(
            f"draw espera un Sprite creado con new_sprite o un sistema de partículas, "
            f"recibió {type(sprite).__name__}."
        )
    if quad is not None and not isinstance(quad, Quad):
        raise TypeError(f"quad debe crearse con new_quad, no ser {type(quad).__name__}.")
    if sprite is _target:
        raise ValueError("Un canvas no se puede dibujar dentro de sí mismo: vuelve antes a la pantalla con set_canvas().")
    width, height = (sprite.width, sprite.height) if quad is None else (quad.width, quad.height)
    if centered:
        origin_x, origin_y = width / 2, height / 2
    if not transform and _plain():
        _blit(sprite._tinted(sprite._scaled(quad, bool(flip_x), _scale), tint), _px(x, y))
        return
    image = sprite._tinted(sprite._image(quad, bool(flip_x)), tint)
    if _plain():
        _draw_transformed(image, (width, height), x, y, angle, scale_x, scale_y, origin_x, origin_y)
        return
    angle = _number("angle", angle)
    sx = _number("scale_x", scale_x)
    sy = sx if scale_y is None else _number("scale_y", scale_y)
    ox, oy = _number("origin_x", origin_x), _number("origin_y", origin_y)
    # La imagen: girada y escalada alrededor de su origen y puesta en (x, y)…
    cos, sin = math.cos(angle), math.sin(angle)
    la, lb, lc, ld = cos * sx, sin * sx, -sin * sy, cos * sy
    local = (la, lb, lc, ld, x - la * ox - lc * oy, y - lb * ox - ld * oy)
    # …y después, la transformación de la cámara.
    _blit_affine(image, width, height, _compose(_tf, local))


def _tint(color: object) -> tuple[int, int, int, int]:
    if not isinstance(color, (list, tuple)):
        raise TypeError(f"color es (r, g, b) o (r, g, b, a), de 0 a 1; se recibió {color!r}.")
    if len(color) not in (3, 4):
        raise ValueError(f"color lleva 3 o 4 canales, (r, g, b) o (r, g, b, a); se recibieron {len(color)}.")
    return _rgba(*color, *([1.0] if len(color) == 3 else []))


def _tinted(image: pygame.Surface, tint: tuple[int, int, int, int]) -> pygame.Surface:
    """Copia de ``image`` multiplicada por el color; la misma si es blanco."""
    if tint == (255, 255, 255, 255):
        return image
    if tint[3] < 255 and not image.get_flags() & pygame.SRCALPHA:
        opaque = image
        image = pygame.Surface(opaque.get_size(), pygame.SRCALPHA)
        image.blit(opaque, (0, 0))
    else:
        image = image.copy()
    image.fill(tint, special_flags=pygame.BLEND_RGBA_MULT)
    return image


def _numbers(**values: object) -> None:
    """Tras un fallo al dibujar: ``TypeError`` o ``ValueError`` claros con el primer valor que no es un número finito.

    Solo se llama cuando algo ya ha fallado, para no cobrar la comprobación en cada figura.
    """
    for name, value in values.items():
        _number(name, value)


def _number(name: str, value: object) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} debe ser un número, no {type(value).__name__}.")
    if not math.isfinite(value):
        raise ValueError(f"{name} debe ser un número finito; se recibió {value}.")
    return float(value)


def _compose(outer: tuple, inner: tuple) -> tuple:
    """La transformación que aplica ``inner`` y después ``outer``."""
    a, b, c, d, e, f = outer
    ia, ib, ic, id_, ie, if_ = inner
    return (a * ia + c * ib, b * ia + d * ib, a * ic + c * id_, b * ic + d * id_,
            a * ie + c * if_ + e, b * ie + d * if_ + f)


def _blit_affine(image: pygame.Surface, width: float, height: float, transform: tuple) -> None:
    """Dibuja ``image`` (de ``width`` × ``height`` píxeles del juego) con ``transform``.

    Se descompone en escala, reflejo y giro; una inclinación (escala desigual
    seguida de giro) no se puede dibujar con Pygame y se pierde.
    """
    a, b, c, d, e, f = transform
    k = _scale
    sx = math.hypot(a, b)
    if sx == 0:
        return
    sy = (a * d - b * c) / sx
    if sy < 0:  # reflejo: se voltea en vertical antes de girar
        image = pygame.transform.flip(image, False, True)
    size = (round(sx * width * k), round(abs(sy) * height * k))
    if size[0] == 0 or size[1] == 0:
        return
    image = pygame.transform.scale(image, size)
    angle = math.atan2(b, a)
    if angle:
        image = pygame.transform.rotate(image, -math.degrees(angle))
    cx, cy = width / 2, height / 2
    center = ((a * cx + c * cy + e) * k, (b * cx + d * cy + f) * k)
    _blit(image, (round(center[0] - image.get_width() / 2), round(center[1] - image.get_height() / 2)))


def _draw_transformed(
    image: pygame.Surface, size: tuple[int, int], x: float, y: float, angle: object, scale_x: object,
    scale_y: object, origin_x: object, origin_y: object,
) -> None:
    """Dibuja ``image`` (de ``size`` píxeles del juego) girada y escalada con su origen en ``(x, y)``."""
    angle = _number("angle", angle)
    sx = _number("scale_x", scale_x)
    sy = sx if scale_y is None else _number("scale_y", scale_y)
    ox, oy = _number("origin_x", origin_x), _number("origin_y", origin_y)
    width, height = size
    # Todo en píxeles de la ventana: la escala del juego se suma a la del dibujo.
    k = _scale
    size = (round(abs(sx) * width * k), round(abs(sy) * height * k))
    if size[0] == 0 or size[1] == 0:
        return  # escala cero: no hay nada que dibujar
    # Reflejo y escala (vecino más próximo: el pixel art no se emborrona).
    if sx < 0 or sy < 0:
        image = pygame.transform.flip(image, sx < 0, sy < 0)
    image = pygame.transform.scale(image, size)
    # Dónde queda el origen dentro de la imagen ya reflejada y escalada.
    origin = (
        (width - ox if sx < 0 else ox) * abs(sx) * k,
        (height - oy if sy < 0 else oy) * abs(sy) * k,
    )
    # Vector del origen al centro, girado como la imagen (y hacia abajo:
    # un ángulo positivo gira en el sentido de las agujas del reloj).
    cx, cy = size[0] / 2 - origin[0], size[1] / 2 - origin[1]
    cos, sin = math.cos(angle), math.sin(angle)
    wx, wy = (x + _tf[4]) * k, (y + _tf[5]) * k  # (x, y) en la ventana
    center = (wx + cx * cos - cy * sin, wy + cx * sin + cy * cos)
    if angle:
        image = pygame.transform.rotate(image, -math.degrees(angle))
    left = center[0] - image.get_width() / 2
    top = center[1] - image.get_height() / 2
    _blit(image, (round(left), round(top)))


def new_particle_system(**settings) -> ParticleSystem:
    """Sistema de partículas: chispas, humo y explosiones.

    Ajustes, todos opcionales; los rangos aceptan un número o ``(mín, máx)``:

    - ``colors``: lista de colores ``(r, g, b)`` o ``(r, g, b, a)``; cada
      partícula toma uno al azar.
    - ``life``: segundos que dura cada partícula. ``speed``: píxeles por
      segundo. ``direction``: grados (0 derecha, 90 abajo). ``size``: lado en
      píxeles. ``gravity``: px/s² hacia abajo. ``limit``: máximo de
      partículas vivas.
    - Desde 0.15: ``end_size`` (tamaño al final de su vida), ``end_color``
      (color al final), ``spin`` (giro en grados por segundo), ``damping``
      (cuánto se frenan) y ``rate`` (partículas por segundo que lanza
      ``update`` desde ``set_position``).
    """
    return ParticleSystem(**settings)


def print(text: object, x: float, y: float) -> None:  # noqa: A001 - nombre corto a propósito
    """Escribe texto con la fuente y el color actuales."""
    _canvas()
    font = _font if _font is not None else set_font(new_font())
    image = font._at(_scale).render(str(text), True, _color[:3])
    if _color[3] < 255:
        image.set_alpha(_color[3])
    if _plain():
        _blit(image, _px(x, y))
        return
    x, y = _number("x", x), _number("y", y)
    width, height = image.get_width() / _scale, image.get_height() / _scale
    _blit_affine(image, width, height, _compose(_tf, (1.0, 0.0, 0.0, 1.0, x, y)))


def printf(text: object, x: float, y: float, width: float, align: str = "left") -> None:
    """Texto dentro de un ancho, alineado a izquierda, centro o derecha.

    Parte las líneas por palabras para que no pasen de ``width`` píxeles (y
    también en cada ``\n``), y las alinea con ``align``: ``"left"``,
    ``"center"`` o ``"right"``. Sirve para centrar el texto de un botón::

        px.graphics.printf("Jugar", button.x, button.y + 10, button.width, "center")
    """
    if not isinstance(align, str):
        raise TypeError(f"align es texto, \"left\", \"center\" o \"right\"; se recibió {align!r}.")
    if align not in ("left", "center", "right"):
        raise ValueError(f"align desconocido: {align!r}; usa 'left', 'center' o 'right'.")
    if isinstance(width, bool) or not isinstance(width, (int, float)):
        raise TypeError(f"width debe ser un número, no {type(width).__name__}.")
    if not width > 0 or not math.isfinite(width):
        raise ValueError(f"width debe ser un número positivo y finito; se recibió {width!r}.")
    x, y = _number("x", x), _number("y", y)
    _canvas()
    font = _font if _font is not None else set_font(new_font())
    line_height = font._at(_scale).get_linesize() / _scale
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
            f"No se encontró {kind} '{path}' en la carpeta del juego "
            f"'{_root}' (ruta resuelta: '{resolved}')."
            + _hints.did_you_mean(_root, path)
        )
    return resolved


def new_sprite(path: PathLike) -> Sprite:
    """Carga una imagen relativa a la carpeta del juego."""
    resolved = _require_file("la imagen", path)
    try:
        image = pygame.image.load(str(resolved))
    except pygame.error as error:
        raise ValueError(f"No se pudo cargar la imagen '{path}': {error}") from error
    return Sprite(image, resolved)


def new_font(path: PathLike | None = None, size: int = DEFAULT_FONT_SIZE) -> Font:
    """Carga una fuente TrueType; sin ruta usa la incluida en PyPex (Noto Sans Bold)."""
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError(f"size debe ser un entero, no {type(size).__name__}.")
    if size <= 0:
        raise ValueError(f"size debe ser positivo; se recibió {size}.")
    if path is None:
        _canvas()
        return Font(_default_font(size), size, None, _default_font)
    resolved = _require_file("la fuente", path)
    try:
        font = pygame.font.Font(str(resolved), size)
    except (pygame.error, OSError) as error:
        raise ValueError(f"No se pudo cargar la fuente '{path}': {error}") from error
    return Font(font, size, resolved, lambda scaled: pygame.font.Font(str(resolved), scaled))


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
    global _surface, _root, _color, _background, _font, _tf, _line_width, _blend, _scissor, _scale
    global _window_scale, _target
    _surface, _root, _scale, _window_scale, _target = surface, root, 1, 1, None
    _color, _background, _font = (255, 255, 255, 255), (0, 0, 0, 255), None
    _tf = _IDENTITY
    _line_width, _blend, _scissor = 1, "alpha", None
    _stack.clear()


def _replace_surface(surface: pygame.Surface) -> None:
    """La ventana cambió de modo o de tamaño (px.window): se dibuja en la nueva."""
    global _surface
    _surface = surface
    if _target is None:
        _surface.set_clip(_scissor)


def _set_scale(scale: int, surface: pygame.Surface) -> None:
    """px.window.set_scale cambió la ventana: se dibuja ampliado en la nueva."""
    global _scale, _window_scale
    _window_scale = scale
    if _target is None:
        _scale = scale
    _replace_surface(surface)
    if _scissor is not None and _target is None:  # el recorte estaba en píxeles de la escala anterior
        set_scissor()


def _reset_transform() -> None:
    global _tf
    _tf = _IDENTITY
    _stack.clear()


def _begin_frame() -> None:
    global _blend, _scissor, _target, _scale
    if _target is not None:  # cada fotograma empieza dibujando en la pantalla
        _target._surface.set_clip(None)
        _target, _scale = None, _window_scale
    _reset_transform()  # cada fotograma empieza sin desplazamiento, mezcla ni recorte
    _blend, _scissor = "alpha", None
    _canvas().set_clip(None)
    _canvas().fill(_background)


def _close() -> None:
    global _surface, _font, _tf, _scale, _window_scale, _target
    _surface, _font, _tf, _scale, _window_scale, _target = None, None, _IDENTITY, 1, 1, None
    _stack.clear()
