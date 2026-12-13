"""Bucle principal de PyPex, al estilo de LÖVE.

El juego define funciones sueltas y llama a ``px.run()``::

    def load(): ...           # una vez, con la ventana ya abierta
    def update(dt): ...       # cada fotograma; dt en segundos
    def draw(): ...           # cada fotograma, con la pantalla ya limpia
    def keypressed(key): ...  # al pulsar una tecla
    def keyreleased(key): ... # al soltarla
    def mousepressed(x, y, button): ...   # al pulsar un botón del ratón
    def mousereleased(x, y, button): ...  # al soltarlo

Todas son opcionales. Orden de un fotograma: eventos y avisos de teclado y
ratón en el orden en que llegaron, ``update(dt)``, limpieza de pantalla, ``draw()`` y
presentación. El motor es dueño de la ventana y del bucle.
"""

from __future__ import annotations

import sys
from collections.abc import Callable, Mapping
from pathlib import Path
from types import ModuleType
from typing import Any

from . import audio, graphics, keyboard, mouse
from ._pygame import Media

__all__ = ["FPS", "MAX_DT", "CALLBACKS", "clamp_dt", "quit", "run"]

FPS = 60
MAX_DT = 0.1
CALLBACKS = ("load", "update", "draw", "keypressed", "keyreleased", "mousepressed", "mousereleased")

_running = False
_quit_requested = False


def clamp_dt(raw: float) -> float:
    """Limita ``dt`` a ``[0, MAX_DT]`` para amortiguar pausas largas."""
    return min(max(raw, 0.0), MAX_DT)


def quit() -> None:  # noqa: A001 - como love.event.quit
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
    return found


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
    global _running, _quit_requested
    if _running:
        raise RuntimeError("px.run() ya está en marcha.")
    if not isinstance(title, str) or not title:
        raise ValueError("title debe ser texto no vacío.")
    for name, value in (("width", width), ("height", height)):
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} debe ser un entero positivo; se recibió {value!r}.")

    get = _lookup(sys._getframe(1).f_globals if game is None else game)
    callbacks = _callbacks(get)
    folder = Path(root).expanduser().resolve() if root is not None else _root_of(get)

    media = Media(title, width, height, FPS)
    _running, _quit_requested = True, False
    try:
        graphics._open(media.open(), folder)
        audio._open(folder)
        keyboard._reset()
        mouse._open()
        if "load" in callbacks:
            callbacks["load"]()
        _loop(media, callbacks)
    finally:
        _running = False
        audio._close()
        graphics._close()
        keyboard._reset()
        mouse._reset()
        media.close()


def _loop(media: Media, callbacks: dict[str, Callable[..., Any]]) -> None:
    update = callbacks.get("update")
    draw = callbacks.get("draw")
    while not _quit_requested:
        events = media.poll_events()
        if media.window_closed(events):
            break
        for event in events:
            # Teclado y ratón, en el orden en que llegaron.
            for name, args in keyboard._handle(event) + mouse._handle(event):
                if name in callbacks:
                    callbacks[name](*args)
        dt = clamp_dt(media.tick())
        if update is not None:
            update(dt)
        graphics._begin_frame()
        if draw is not None:
            draw()
        media.present()
