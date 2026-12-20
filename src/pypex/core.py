# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Bucle principal de PyPex.

El juego define funciones sueltas y llama a ``px.run()``::

    def load(): ...           # una vez, con la ventana ya abierta
    def update(dt): ...       # cada fotograma; dt en segundos
    def draw(): ...           # cada fotograma, con la pantalla ya limpia
    def keypressed(key): ...  # al pulsar una tecla
    def keyreleased(key): ... # al soltarla
    def mousepressed(x, y, button): ...   # al pulsar un botón del ratón
    def mousereleased(x, y, button): ...  # al soltarlo
    def textinput(text): ...  # texto escrito (desde 0.6)
    def wheelmoved(x, y): ... # rueda del ratón (desde 0.6)
    def quit(): ...           # al cerrar; devolver True lo impide (desde 0.6)

Todas son opcionales. Orden de un fotograma: eventos y avisos de teclado y
ratón en el orden en que llegaron, ``update(dt)``, limpieza de pantalla, ``draw()`` y
presentación. El motor es dueño de la ventana y del bucle.
"""

from __future__ import annotations

import asyncio
import sys
import time
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Any

import pygame

from . import _hints, audio, gamepad, graphics, keyboard, mouse, save, scene, timer, window
from ._pygame import Media
from ._stats import Stats

__all__ = ["FPS", "MAX_DT", "CALLBACKS", "clamp_dt", "quit", "run"]

FPS = 60
MAX_DT = 0.1
CALLBACKS = tuple(_hints.PARAMETERS)  # las funciones que puede escribir el juego

_running = False
_quit_requested = False
_runs = 0  # veces que se llamó a run(); el comando pypex lo usa para avisar


@dataclass
class _Options:
    """Opciones de ``pypex run`` (desde 0.4, D-037); no son API del juego."""

    frames: int | None = None  # cerrar tras este número de fotogramas
    fixed_step: bool = False  # dt fijo de 1/FPS sin esperar: sin pantalla y repetible
    screenshot: Path | None = None  # guardar el último fotograma dibujado
    stats: bool = False  # caja de FPS y milisegundos encima del juego


_options = _Options()


def clamp_dt(raw: float) -> float:
    """Limita ``dt`` a ``[0, MAX_DT]`` para amortiguar pausas largas."""
    return min(max(raw, 0.0), MAX_DT)


def quit() -> None:  # noqa: A001 - nombre corto, como print
    """Cierra el juego al terminar el fotograma actual."""
    global _quit_requested
    _quit_requested = True


def _lookup(game: object) -> Callable[[str], Any]:
    """Lee nombres de un diccionario o, si no lo es, de los atributos del objeto."""
    if isinstance(game, Mapping):
        return lambda name: game.get(name)
    return lambda name: getattr(game, name, None)


def _callbacks(get: Callable[[str], Any]) -> dict[str, Callable[..., Any]]:
    found = {}
    for name in CALLBACKS:
        function = get(name)
        if function is None:
            continue
        if not callable(function):
            raise TypeError(f"{name} debe ser una función, no {type(function).__name__}.")
        found[name] = function
    _hints.check_parameters(found)
    return found


def _names(game: object) -> dict[str, Any]:
    if isinstance(game, Mapping):
        return {name: value for name, value in game.items() if isinstance(name, str)}
    return {name: getattr(game, name, None) for name in dir(game)}


def _warn_similar_names(game: object, callbacks: dict[str, Callable[..., Any]]) -> None:
    for notice in _hints.similar_names(_names(game), set(callbacks)):
        print(notice, file=sys.stderr)


def _root_of(get: Callable[[str], Any]) -> Path:
    """Carpeta del archivo que define el juego; si no hay archivo, la actual."""
    file = get("__file__")
    return Path(file).resolve().parent if file else Path.cwd()


def run(
    title: str = "PyPex",
    width: int = 800,
    height: int = 600,
    *,
    game: ModuleType | Mapping[str, Any] | object | None = None,
    root: str | Path | None = None,
) -> None:
    """Abre la ventana y ejecuta el juego hasta que se cierre.

    Por defecto busca ``load``, ``update``, ``draw``, ``keypressed``,
    ``keyreleased``, ``mousepressed`` y ``mousereleased`` en el archivo que
    llama a ``run``. ``game`` permite
    indicar otro módulo, diccionario u objeto con esas funciones. Las rutas de
    recursos se resuelven desde la carpeta de ese archivo, o desde ``root``.
    """
    global _running, _quit_requested, _runs
    if _running:
        raise RuntimeError("px.run() ya está en marcha.")
    if not isinstance(title, str):
        raise TypeError(f"title debe ser texto, no {type(title).__name__}.")
    if not title:
        raise ValueError("title debe ser texto no vacío.")
    for name, value in (("width", width), ("height", height)):
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError(f"{name} debe ser un entero, no {type(value).__name__}.")
        if value <= 0:
            raise ValueError(f"{name} debe ser un entero positivo; se recibió {value!r}.")

    _runs += 1
    source = sys._getframe(1).f_globals if game is None else game
    get = _lookup(source)
    callbacks = _callbacks(get)
    _warn_similar_names(source, callbacks)
    folder = Path(root).expanduser().resolve() if root is not None else _root_of(get)

    media = Media(title, width, height, FPS, fixed_dt=1 / FPS if _options.fixed_step else None)
    _running, _quit_requested = True, False
    frames = _session(media, callbacks, folder, title)
    if sys.platform == "emscripten":
        # En el navegador (pygbag) el bucle cede el control en cada fotograma y
        # asyncio.run vuelve en seguida: la partida sigue sola hasta cerrarse.
        asyncio.run(_drive(frames))
        return
    for _ in frames:
        pass


async def _drive(frames: Iterator[None]) -> None:
    for _ in frames:
        await asyncio.sleep(0)  # el navegador dibuja el fotograma y atiende sus eventos


def _session(media: Media, callbacks: dict[str, Callable[..., Any]], folder: Path, title: str) -> Iterator[None]:
    """La partida entera, un fotograma cada vez: abre todo, ``load``, el bucle y lo cierra."""
    global _running
    try:
        graphics._open(media.open(), folder)
        window._open(media)
        timer._open()
        save._open(title, headless=_options.fixed_step)
        audio._open(folder)
        keyboard._reset()
        mouse._open()
        gamepad._open()
        scene._open()
        if "load" in callbacks:
            callbacks["load"]()
        yield from _loop(media, callbacks)
        if _options.screenshot is not None:
            _options.screenshot.parent.mkdir(parents=True, exist_ok=True)
            pygame.image.save(media.surface, str(_options.screenshot))
    except Exception as error:
        _hints.annotate(error, folder)
        raise
    finally:
        _running = False
        scene._close()
        timer._close()
        save._close()
        window._close()
        audio._close()
        graphics._close()
        keyboard._reset()
        mouse._reset()
        gamepad._reset()
        media.close()


def _confirm_quit(callbacks: dict[str, Callable[..., Any]]) -> bool:
    """Llama a ``quit`` del juego y de la escena de arriba; ``True`` en alguna lo impide."""
    cancel = False
    if "quit" in callbacks and callbacks["quit"]() is True:
        cancel = True
    if scene._quit_cancelled():
        cancel = True
    return not cancel


def _loop(media: Media, callbacks: dict[str, Callable[..., Any]]) -> Iterator[None]:
    """Fotogramas hasta cerrar; cede después de presentar cada uno."""
    global _quit_requested
    update = callbacks.get("update")
    draw = callbacks.get("draw")
    stats = Stats() if _options.stats else None
    frames = 0
    while True:
        if _quit_requested:
            _quit_requested = False
            if _confirm_quit(callbacks):
                break
        events = media.poll_events()
        if media.window_closed(events) and _confirm_quit(callbacks):
            break
        for event in events:
            # Teclado, ratón y mandos, en el orden en que llegaron.
            for name, args in keyboard._handle(event) + mouse._handle(event) + gamepad._handle(event):
                if name in callbacks:
                    callbacks[name](*args)
                scene._dispatch(name, args)
        dt = clamp_dt(media.tick())
        timer._tick(dt)
        audio._feed()
        start = time.perf_counter()
        if update is not None:
            update(dt)
        scene._dispatch("update", (dt,))
        middle = time.perf_counter()
        graphics._begin_frame()
        if draw is not None:
            draw()
        scene._draw()
        if stats is not None:
            end = time.perf_counter()
            stats.add(middle - start, end - middle, end)
            stats.draw(media.surface)
        media.present()
        yield
        frames += 1
        if _options.frames is not None and frames >= _options.frames:
            break
