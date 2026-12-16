# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Efectos de sonido y música.

Se usa como módulo::

    def load():
        global disparo
        disparo = px.audio.new_source("sounds/shoot.wav")

    def keypressed(key):
        if key == "space":
            disparo.play()

Carga los sonidos en ``load()``. Si el equipo no tiene salida de audio, PyPex
funciona en **modo silencioso**: cargar y reproducir no hacen nada, pero el
juego sigue funcionando. ``px.audio.is_available()`` dice si hay sonido.
"""

from __future__ import annotations

import os
import weakref
from pathlib import Path

import pygame

from . import _hints

__all__ = [
    "Source",
    "get_volume",
    "is_available",
    "new_source",
    "set_volume",
    "stop",
]

PathLike = str | os.PathLike[str]

# Estado del módulo.
_running = False
_root: Path = Path.cwd()
_master = 1.0
_sources: weakref.WeakSet[Source] = weakref.WeakSet()


def _volume(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} espera un número entre 0.0 y 1.0, no {type(value).__name__}.")
    if not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} espera un valor entre 0.0 y 1.0; se recibió {value}.")
    return float(value)


class Source:
    """Sonido cargado con ``new_source``.

    Cada ``play()`` lo reproduce desde el principio; si ya sonaba, se reinicia,
    Para que el mismo efecto suene varias veces a la vez, carga
    varias copias con ``new_source``.
    """

    def __init__(self, sound: pygame.mixer.Sound | None, path: Path) -> None:
        self._sound = sound
        self._channel: pygame.mixer.Channel | None = None
        self._volume = 1.0
        self._looping = False
        self._paused = False
        self.path = path

    def play(self) -> None:
        """Reproduce el sonido desde el principio (o lo reanuda si estaba en pausa)."""
        if self._sound is None:
            return
        if self._paused and self._channel is not None:
            self._channel.unpause()
            self._paused = False
            return
        self.stop()
        self._channel = self._sound.play(loops=-1 if self._looping else 0)
        self._apply_volume()

    def stop(self) -> None:
        """Detiene el sonido."""
        if self._sound is not None:
            self._sound.stop()
        self._channel = None
        self._paused = False

    def pause(self) -> None:
        """Pausa el sonido; ``play()`` lo reanuda donde se quedó."""
        if self.is_playing():
            assert self._channel is not None
            self._channel.pause()
            self._paused = True

    def is_playing(self) -> bool:
        """``True`` mientras suena (no en pausa ni terminado)."""
        if self._paused or self._channel is None:
            return False
        return bool(self._channel.get_busy()) and self._channel.get_sound() is self._sound

    def set_looping(self, looping: bool) -> None:
        """Repetir sin fin (música de fondo). Se aplica en el siguiente ``play()``."""
        if not isinstance(looping, bool):
            raise TypeError(f"set_looping espera True o False, no {looping!r}.")
        self._looping = looping

    def is_looping(self) -> bool:
        return self._looping

    def set_volume(self, volume: float) -> None:
        """Volumen de este sonido, de 0.0 a 1.0."""
        self._volume = _volume("set_volume", volume)
        self._apply_volume()

    def get_volume(self) -> float:
        return self._volume

    def get_duration(self) -> float:
        """Duración en segundos; 0.0 en modo silencioso."""
        return self._sound.get_length() if self._sound is not None else 0.0

    def _apply_volume(self) -> None:
        if self._sound is not None:
            self._sound.set_volume(self._volume * _master)

    def __repr__(self) -> str:
        mode = "" if self._sound is not None else ", silencioso"
        return f"Source({str(self.path)!r}{mode})"


def is_available() -> bool:
    """``True`` si hay salida de audio; si no, los sonidos son silenciosos."""
    return _running and pygame.mixer.get_init() is not None


def new_source(path: PathLike) -> Source:
    """Carga un sonido (WAV u OGG) relativo a la carpeta del juego.

    Si el archivo no existe, el error
    muestra la ruta pedida y la carpeta del juego.
    """
    if not _running:
        raise RuntimeError(
            "px.audio solo funciona con el juego en marcha: carga sonidos en load()."
        )
    if isinstance(path, bool) or not isinstance(path, (str, os.PathLike)):
        raise TypeError(f"Una ruta de sonido debe ser texto o Path, no {type(path).__name__}.")
    candidate = Path(path).expanduser()
    resolved = candidate if candidate.is_absolute() else (_root / candidate).resolve()
    if not resolved.is_file():
        raise FileNotFoundError(
            f"No se encontró el sonido '{path}' en la carpeta del juego "
            f"'{_root}' (ruta resuelta: '{resolved}')."
            + _hints.did_you_mean(_root, path)
        )
    sound = None
    if is_available():
        try:
            sound = pygame.mixer.Sound(str(resolved))
        except (pygame.error, OSError) as error:
            raise ValueError(f"No se pudo cargar el sonido '{path}': {error}") from error
    source = Source(sound, resolved)
    source._apply_volume()
    _sources.add(source)
    return source


def set_volume(volume: float) -> None:
    """Volumen general de todos los sonidos, de 0.0 a 1.0."""
    global _master
    _master = _volume("set_volume", volume)
    for source in list(_sources):
        source._apply_volume()


def get_volume() -> float:
    return _master


def stop() -> None:
    """Detiene todos los sonidos."""
    for source in list(_sources):
        source.stop()


# --- Enlace con el motor -----------------------------------------------------


def _open(root: Path) -> None:
    global _running, _root, _master
    _running, _root, _master = True, root, 1.0
    _sources.clear()


def _close() -> None:
    global _running
    stop()
    # El mezclador se cierra con la ventana: los sonidos que el juego aún
    # guarde pasan a ser silenciosos en lugar de fallar si se vuelven a usar.
    for source in list(_sources):
        source._sound = source._channel = None
    _sources.clear()
    _running = False
