# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Mapas de mosaicos escritos como texto.

Un nivel es un texto con un carácter por casilla::

    ..........
    ..P....o..
    ##########

``px.tilemap.load("levels/1.txt")`` lo lee desde la carpeta del juego y
devuelve un ``TileMap``. Qué significa cada carácter lo decide el juego: el
mapa solo guarda caracteres, responde preguntas sobre ellos y los dibuja con
las imágenes que se le indiquen.
"""

from __future__ import annotations

import math
import os
from collections import deque
from collections.abc import Mapping
from pathlib import Path

from . import graphics
from .rect import Rect

__all__ = ["Hit", "TileMap", "from_text", "load"]

PathLike = str | os.PathLike[str]
DEFAULT_TILE_SIZE = 32


class Hit:
    """Por qué lados chocó un ``TileMap.move``.

    ``bottom`` es el suelo (apoyado), ``top`` el techo, ``left`` y ``right``
    las paredes. Vale ``True`` en un ``if`` si chocó por algún lado.
    """

    __slots__ = ("left", "right", "top", "bottom")

    def __init__(self) -> None:
        self.left = self.right = self.top = self.bottom = False

    def __bool__(self) -> bool:
        return self.left or self.right or self.top or self.bottom

    def __repr__(self) -> str:
        sides = [name for name in self.__slots__ if getattr(self, name)]
        return f"Hit({', '.join(sides)})"


class TileMap:
    """Rejilla de caracteres con un tamaño de casilla en píxeles.

    Las casillas se indican con ``(col, row)``: columna de izquierda a derecha
    y fila de arriba abajo, empezando en 0.
    """

    def __init__(self, rows: list[str], tile_size: int, path: Path | None = None) -> None:
        self._cells = [list(row) for row in rows]
        self.tile_size = tile_size
        self.path = path

    @property
    def width(self) -> int:
        """Número de columnas."""
        return len(self._cells[0])

    @property
    def height(self) -> int:
        """Número de filas."""
        return len(self._cells)

    @property
    def pixel_width(self) -> int:
        return self.width * self.tile_size

    @property
    def pixel_height(self) -> int:
        return self.height * self.tile_size

    def inside(self, col: int, row: int) -> bool:
        """``True`` si la casilla existe en el mapa."""
        _cell(col, row)
        return 0 <= col < self.width and 0 <= row < self.height

    def get(self, col: int, row: int, default: str = ".") -> str:
        """Carácter de una casilla; fuera del mapa devuelve ``default``."""
        if not self.inside(col, row):
            return default
        return self._cells[row][col]

    def set(self, col: int, row: int, char: str) -> None:
        """Cambia una casilla, por ejemplo al recoger una moneda."""
        if not isinstance(char, str) or len(char) != 1:
            raise ValueError(f"Una casilla es un solo carácter; se recibió {char!r}.")
        if not self.inside(col, row):
            raise IndexError(
                f"La casilla ({col}, {row}) está fuera del mapa de "
                f"{self.width}×{self.height}."
            )
        self._cells[row][col] = char

    def find(self, char: str) -> list[tuple[int, int]]:
        """Todas las casillas ``(col, row)`` con ese carácter, fila a fila."""
        return [
            (col, row)
            for row, cells in enumerate(self._cells)
            for col, cell in enumerate(cells)
            if cell == char
        ]

    def cell_at(self, x: float, y: float) -> tuple[int, int]:
        """Casilla que contiene el píxel ``(x, y)`` (puede quedar fuera del mapa)."""
        _finite("x", x), _finite("y", y)
        return math.floor(x / self.tile_size), math.floor(y / self.tile_size)

    def cell_rect(self, col: int, row: int) -> Rect:
        """Rectángulo en píxeles que ocupa una casilla."""
        _cell(col, row)
        size = self.tile_size
        return Rect(col * size, row * size, size, size)

    def cells_in(self, rect: Rect) -> list[tuple[int, int]]:
        """Casillas que se solapan con un rectángulo (incluidas las de fuera)."""
        size = self.tile_size
        first_col, first_row = math.floor(rect.left / size), math.floor(rect.top / size)
        # El borde derecho e inferior no cuentan: un Rect que solo toca la
        # casilla siguiente no la ocupa, igual que en Rect.overlaps.
        last_col = math.ceil(rect.right / size) - 1
        last_row = math.ceil(rect.bottom / size) - 1
        return [
            (col, row)
            for row in range(first_row, last_row + 1)
            for col in range(first_col, last_col + 1)
        ]

    def find_path(
        self, start: tuple[int, int], goal: tuple[int, int], solid: str = "#"
    ) -> list[tuple[int, int]] | None:
        """Camino más corto de ``start`` a ``goal``, casilla a casilla.

        Devuelve la lista de ``(col, row)`` desde ``start`` hasta ``goal``,
        ambas incluidas, moviéndose en 4 direcciones (sin diagonales) y sin
        pisar casillas cuyo carácter esté en ``solid``. Si no hay camino,
        devuelve ``None``. Entre varios caminos igual de cortos elige siempre
        el mismo. La casilla de salida puede ser sólida: así algo que está
        encima de una casilla recién bloqueada todavía puede salir.
        """
        if not isinstance(solid, str):
            raise TypeError(f"solid debe ser un texto con caracteres, como \"#T\"; se recibió {solid!r}.")
        start, goal = self._cell_arg("start", start), self._cell_arg("goal", goal)
        if self.get(*goal) in solid:
            return None
        # Búsqueda en anchura: con pasos de igual coste da el camino más corto.
        came_from: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
        frontier = deque([start])
        cells, width, height = self._cells, self.width, self.height  # casillas ya comprobadas: sin get()
        while frontier:
            cell = frontier.popleft()
            if cell == goal:
                path = []
                while cell is not None:
                    path.append(cell)
                    cell = came_from[cell]
                return path[::-1]
            col, row = cell
            # Orden fijo de vecinos: el desempate es siempre el mismo.
            for step in ((col + 1, row), (col, row + 1), (col - 1, row), (col, row - 1)):
                c, r = step
                if step not in came_from and 0 <= c < width and 0 <= r < height and cells[r][c] not in solid:
                    came_from[step] = cell
                    frontier.append(step)
        return None

    def _cell_arg(self, name: str, cell: object) -> tuple[int, int]:
        """Comprueba que ``cell`` es una casilla ``(col, row)`` dentro del mapa."""
        if (
            not isinstance(cell, tuple)
            or len(cell) != 2
            or any(isinstance(v, bool) or not isinstance(v, int) for v in cell)
        ):
            raise TypeError(f"{name} debe ser una casilla (col, row) de enteros; se recibió {cell!r}.")
        if not self.inside(*cell):
            raise ValueError(f"{name} {cell} está fuera del mapa de {self.width}x{self.height}.")
        return cell

    def move(self, rect: Rect, dx: float, dy: float, solid: str = "#") -> Hit:
        """Mueve ``rect`` sin meterlo en casillas sólidas y dice dónde chocó.

        ``solid`` son los caracteres que no se pueden atravesar. Primero se
        mueve en horizontal y después en vertical; al chocar, ``rect`` queda
        pegado a la casilla. Avanza en pasos de medio mosaico como mucho, así
        que no atraviesa nada aunque ``dx`` o ``dy`` sean grandes. Cambia
        ``rect`` y devuelve un ``Hit``. Fuera del mapa no hay nada sólido.
        """
        if not isinstance(rect, Rect):
            raise TypeError(f"move espera un px.Rect, no {type(rect).__name__}.")
        _finite("dx", dx), _finite("dy", dy)
        if not isinstance(solid, str):
            raise TypeError(f"solid debe ser un texto con caracteres, como \"#B\"; se recibió {solid!r}.")
        hit = Hit()
        self._slide(rect, dx, "x", solid, hit)
        self._slide(rect, dy, "y", solid, hit)
        return hit

    def _slide(self, rect: Rect, distance: float, axis: str, solid: str, hit: Hit) -> None:
        """Mueve en un solo eje, en pasos, y se detiene en la primera casilla sólida."""
        if distance == 0:
            return
        size = self.tile_size
        steps = math.ceil(abs(distance) / (size / 2))
        step = distance / steps
        for _ in range(steps):
            setattr(rect, axis, getattr(rect, axis) + step)
            blocked = [cell for cell in self.cells_in(rect) if self.get(*cell) in solid]
            if not blocked:
                continue
            if axis == "x":
                if step > 0:
                    rect.x = min(col for col, _ in blocked) * size - rect.width
                    hit.right = True
                else:
                    rect.x = (max(col for col, _ in blocked) + 1) * size
                    hit.left = True
            else:
                if step > 0:
                    rect.y = min(row for _, row in blocked) * size - rect.height
                    hit.bottom = True
                else:
                    rect.y = (max(row for _, row in blocked) + 1) * size
                    hit.top = True
            return

    def draw(self, images: Mapping[str, graphics.Sprite], x: float = 0, y: float = 0) -> None:
        """Dibuja las casillas visibles con la imagen de su carácter.

        ``images`` asocia caracteres a sprites; los caracteres sin imagen (como
        ``"."``) no se dibujan. ``(x, y)`` es dónde queda la esquina superior
        izquierda del mapa. Solo se dibujan las casillas que caben en pantalla.
        """
        size = self.tile_size
        left, top, width, height = graphics._visible_area()
        first_col = max(0, math.floor((left - x) / size))
        first_row = max(0, math.floor((top - y) / size))
        # Como en cells_in: la casilla que empieza justo en el borde no se ve.
        last_col = min(self.width - 1, math.ceil((left + width - x) / size) - 1)
        last_row = min(self.height - 1, math.ceil((top + height - y) / size) - 1)
        for row in range(first_row, last_row + 1):
            cells = self._cells[row]
            for col in range(first_col, last_col + 1):
                sprite = images.get(cells[col])
                if sprite is not None:
                    graphics.draw(sprite, x + col * size, y + row * size)

    def __str__(self) -> str:
        return "\n".join("".join(cells) for cells in self._cells)

    def __repr__(self) -> str:
        origin = f"{str(self.path)!r}, " if self.path is not None else ""
        return f"TileMap({origin}{self.width}×{self.height}, casilla {self.tile_size})"


def _cell(col: object, row: object) -> None:
    if type(col) is not int or type(row) is not int:  # type(True) es bool: también se rechaza
        raise TypeError(
            f"Una casilla se indica con dos enteros (col, row); se recibió ({col!r}, {row!r}). "
            "Para pasar de píxeles a casilla usa cell_at(x, y)."
        )


def _finite(name: str, value: object) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} debe ser un número, no {type(value).__name__}.")
    if not math.isfinite(value):
        raise ValueError(f"{name} debe ser un número finito; se recibió {value}.")


def _rows(text: str, origin: str) -> list[str]:
    if not isinstance(text, str):
        raise TypeError(f"Un mapa es texto, no {type(text).__name__}.")
    rows = text.splitlines()
    # Se ignoran líneas vacías al principio y al final (saltos de línea finales).
    while rows and not rows[0].strip():
        rows.pop(0)
    while rows and not rows[-1].strip():
        rows.pop()
    if not rows:
        raise ValueError(f"El mapa {origin} está vacío.")
    width = len(rows[0])
    for number, row in enumerate(rows, start=1):
        if len(row) != width:
            raise ValueError(
                f"Todas las filas del mapa {origin} deben medir lo mismo: la fila "
                f"{number} mide {len(row)} y la primera {width}."
            )
    return rows


def _tile_size(size: int) -> int:
    if isinstance(size, bool) or not isinstance(size, int):
        raise TypeError(f"tile_size debe ser un entero, no {type(size).__name__}.")
    if size <= 0:
        raise ValueError(f"tile_size debe ser un entero positivo; se recibió {size!r}.")
    return size


def from_text(text: str, tile_size: int = DEFAULT_TILE_SIZE) -> TileMap:
    """Crea un mapa desde un texto; funciona también sin el juego en marcha."""
    return TileMap(_rows(text, "de texto"), _tile_size(tile_size))


def load(path: PathLike, tile_size: int = DEFAULT_TILE_SIZE) -> TileMap:
    """Lee un mapa desde un archivo de texto relativo a la carpeta del juego."""
    graphics._canvas()  # mismo aviso que las imágenes: cargar en load()
    resolved = graphics._require_file("el mapa", path)
    rows = _rows(resolved.read_text(encoding="utf-8"), repr(str(path)))
    return TileMap(rows, _tile_size(tile_size), resolved)
