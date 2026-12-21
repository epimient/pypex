# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Escenas: dividir un juego en pantallas sin cambiar cómo se escribe (desde 0.5, D-039).

Una escena es lo mismo que un juego: un módulo (o un diccionario, o un objeto)
con ``load``, ``update(dt)``, ``draw``, ``keypressed``… Además puede tener::

    def enter(...): ...   # cada vez que se pone arriba con switch o push
    def leave(): ...      # cuando se quita con switch o pop
    def pause(): ...      # cuando otra escena se pone encima con push
    def resume(): ...     # cuando vuelve a quedar arriba tras un pop

Las escenas forman una pila. Solo la de arriba recibe ``update`` y la entrada
(teclado y ratón); todas se dibujan, de abajo arriba, para que una pausa deje
ver la partida congelada debajo. ``load()`` se llama una sola vez por escena,
la primera vez que se usa. Todo es opcional: un juego sin escenas no cambia.

Las funciones del archivo que llama a ``px.run()`` se siguen llamando, antes
que las de la escena de arriba.
"""

from __future__ import annotations

import inspect
import sys
from collections.abc import Callable
from typing import Any

from . import _hints, graphics

__all__ = ["current", "pop", "push", "switch"]

_running = False
_stack: list[tuple[object, dict[str, Callable[..., Any]]]] = []
# Por id, porque un diccionario no sirve de clave. Se guarda también la escena:
# si se borrara, Python daría su id a otra y esa se quedaría sin load().
_loaded: dict[int, object] = {}


def _check_running(name: str) -> None:
    if not _running:
        raise RuntimeError(
            f"px.scene.{name} solo funciona con el juego en marcha: cambia de escena "
            "en load() o después."
        )


def _callbacks(scene: object) -> dict[str, Callable[..., Any]]:
    """Funciones de la escena, comprobadas como las del juego."""
    if inspect.isclass(scene):
        raise TypeError(
            f"Una escena es un módulo, un diccionario o un objeto; se recibió la clase "
            f"{scene.__name__}. Pasa un objeto: {scene.__name__}()."
        )
    if scene is None or isinstance(scene, (str, int, float, bool)):
        raise TypeError(
            "Una escena es un módulo, un diccionario o un objeto con funciones "
            f"(load, update, draw…), no {type(scene).__name__}."
        )
    from .core import _lookup, _names

    get = _lookup(scene)
    found = {}
    for name in _hints.SCENE_PARAMETERS:
        function = get(name)
        if function is None:
            continue
        if not callable(function):
            raise TypeError(f"{name} de la escena debe ser una función, no {type(function).__name__}.")
        found[name] = function
    _hints.check_parameters(found, _hints.SCENE_PARAMETERS)
    for notice in _hints.similar_names(_names(scene), set(found), _hints.SCENE_PARAMETERS):
        print(notice, file=sys.stderr)
    return found


def _call(callbacks: dict[str, Callable[..., Any]], name: str, *args: Any, **kwargs: Any) -> None:
    function = callbacks.get(name)
    if function is not None:
        function(*args, **kwargs)


def _start(
    scene: object, callbacks: dict[str, Callable[..., Any]], args: tuple[Any, ...],
    kwargs: dict[str, Any],
) -> None:
    _stack.append((scene, callbacks))
    if id(scene) not in _loaded:
        _loaded[id(scene)] = scene
        _call(callbacks, "load")
    _call(callbacks, "enter", *args, **kwargs)


def switch(scene: object, *args: Any, **kwargs: Any) -> None:
    """Cambia a ``scene``: quita todas las escenas (``leave``) y pone esta (``enter``).

    Los argumentos se pasan a ``enter`` de la escena nueva.
    """
    _check_running("switch")
    callbacks = _callbacks(scene)  # se comprueba antes de quitar nada
    while _stack:
        _, removed = _stack.pop()
        _call(removed, "leave")
    _start(scene, callbacks, args, kwargs)


def push(scene: object, *args: Any, **kwargs: Any) -> None:
    """Pone ``scene`` encima de la actual, que queda congelada (``pause``) debajo."""
    _check_running("push")
    callbacks = _callbacks(scene)
    if _stack:
        _call(_stack[-1][1], "pause")
    _start(scene, callbacks, args, kwargs)


def pop() -> None:
    """Quita la escena de arriba (``leave``) y la de debajo sigue (``resume``)."""
    _check_running("pop")
    if len(_stack) < 2:
        raise RuntimeError(
            "px.scene.pop() necesita una escena debajo: usa push() para poner una encima "
            "o switch() para cambiar de escena."
        )
    _, removed = _stack.pop()
    _call(removed, "leave")
    _call(_stack[-1][1], "resume")


def current() -> object | None:
    """La escena de arriba, o ``None`` si el juego no usa escenas."""
    return _stack[-1][0] if _stack else None


# --- Enlace con el motor -----------------------------------------------------


def _dispatch(name: str, args: tuple[Any, ...]) -> None:
    """``update`` y la entrada, solo para la escena de arriba."""
    if _stack:
        _call(_stack[-1][1], name, *args)


def _quit_cancelled() -> bool:
    """``quit`` de la escena de arriba; ``True`` si pide no cerrar."""
    if not _stack:
        return False
    function = _stack[-1][1].get("quit")
    return function is not None and function() is True


def _draw() -> None:
    """Todas las escenas, de abajo arriba; cada una empieza sin desplazamiento."""
    for _, callbacks in list(_stack):
        if "draw" in callbacks:
            graphics._reset_transform()
            callbacks["draw"]()


def _open() -> None:
    global _running
    _running = True
    _stack.clear()
    _loaded.clear()


def _close() -> None:
    global _running
    _running = False
    _stack.clear()
    _loaded.clear()
