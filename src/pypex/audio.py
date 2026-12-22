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

import array
import os
import weakref
from collections import OrderedDict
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
_music: Source | None = None  # la fuente "stream" que ocupa pygame.mixer.music (solo hay una)
KINDS = ("static", "stream")
PITCH_RANGE = (0.25, 4.0)
PITCH_CACHE = 8  # tonos ya calculados que guarda cada sonido
CHUNK_SECONDS = 0.07  # un bucle con tono suena a trozos de este largo, preparados al momento
_live: set[Source] = set()  # bucles que suenan a trozos y piden el siguiente en cada fotograma
# Formato de muestra de Pygame → tipo de array de la biblioteca estándar.
_SAMPLE_TYPES = {-8: "b", 8: "B", -16: "h", 16: "H", -32: "i", 32: "f"}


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

    def __init__(self, sound: pygame.mixer.Sound | None, path: Path, kind: str = "static",
                 audible: bool = True) -> None:
        self._original = sound  # el sonido con su tono de verdad
        self._sound = sound  # el que suena: el original o uno con otro tono
        self._channel: pygame.mixer.Channel | None = None
        self._volume = 1.0
        self._looping = False
        self._paused = False
        self._kind = kind
        self._audible = audible  # una fuente "stream" no tiene Sound, pero suena si hay mezclador
        self._pan = 0.0
        self._pitch = 1.0
        self._pitched: OrderedDict[float, pygame.mixer.Sound] = OrderedDict()
        self._duration: float | None = None
        self._live = False  # suena a trozos: su tono cambia mientras suena (desde 0.13, D-077)
        self._samples: array.array | None = None  # las muestras del original, para los trozos
        self._pos = 0.0  # por qué muestra del original va
        self._chunks: list[pygame.mixer.Sound] = []  # el trozo que suena y el que espera
        self.path = path

    @property
    def kind(self) -> str:
        """``"static"`` (todo en memoria) o ``"stream"`` (se lee a trozos: música) (desde 0.10)."""
        return self._kind

    def play(self) -> None:
        """Reproduce el sonido desde el principio (o lo reanuda si estaba en pausa)."""
        global _music
        if self._kind == "stream":
            if not self._audible:
                return
            if self._paused and _music is self:
                pygame.mixer.music.unpause()
                self._paused = False
                return
            if _music is not None and _music is not self:
                _music.stop()  # solo hay una música a la vez
            try:
                pygame.mixer.music.load(str(self.path))
            except pygame.error as error:
                raise ValueError(f"No se pudo leer la música '{self.path.name}': {error}") from error
            pygame.mixer.music.play(loops=-1 if self._looping else 0)
            _music, self._paused = self, False
            self._apply_volume()
            return
        if self._sound is None:
            return
        if self._paused and self._channel is not None:
            self._channel.unpause()
            self._paused = False
            return
        self.stop()
        if self._looping and self._pitch != 1.0:
            self._start_live()
            return
        if self._pitch != 1.0 and self._sound is self._original:
            self._sound = self._prepared()  # el tono se puso cuando aún era un bucle
        self._channel = self._sound.play(loops=-1 if self._looping else 0)
        self._apply_volume()

    def _start_live(self) -> None:
        """Bucle con tono: suena a trozos y cada uno lleva el tono del momento."""
        self._live, self._pos = True, 0.0
        self._channel = pygame.mixer.find_channel(True)
        first = self._next_chunk()
        self._channel.play(first)
        self._chunks = [first]
        _live.add(self)
        self._apply_pan()
        self._feed()

    def _next_chunk(self) -> pygame.mixer.Sound:
        """El siguiente trozo del bucle, leído a la velocidad del tono actual."""
        frequency, size, channels = pygame.mixer.get_init()
        if self._samples is None:
            self._samples = array.array(_SAMPLE_TYPES.get(size, "h"), self._original.get_raw())
        samples, frames = self._samples, len(self._samples) // channels
        count, start, pitch = int(frequency * CHUNK_SECONDS), self._pos, self._pitch
        picks = [int(start + i * pitch) % frames * channels for i in range(count)]
        self._pos = (start + count * pitch) % frames
        if channels == 1:
            out = array.array(samples.typecode, [samples[j] for j in picks])
        else:
            out = array.array(samples.typecode, [samples[j + c] for j in picks for c in range(channels)])
        chunk = pygame.mixer.Sound(buffer=out.tobytes())
        chunk.set_volume(self._volume * _master)
        return chunk

    def _feed(self) -> None:
        """Deja preparado el trozo siguiente; el motor la llama en cada fotograma."""
        channel = self._channel
        if not self._live or channel is None or self._paused:
            return
        if channel.get_sound() not in self._chunks:
            if channel.get_busy():  # otro sonido se quedó con el canal
                self.stop()
                return
            first = self._next_chunk()  # un fotograma muy largo lo dejó sin nada que sonar
            channel.play(first)
            self._chunks = [first]
            self._apply_pan()
        if channel.get_queue() is None:
            following = self._next_chunk()
            channel.queue(following)
            self._chunks = [channel.get_sound(), following]

    def stop(self) -> None:
        """Detiene el sonido."""
        global _music
        if self._kind == "stream":
            if _music is self:
                pygame.mixer.music.stop()
                _music = None
            self._paused = False
            return
        if self._live and self._channel is not None:
            self._channel.stop()
        self._live, self._chunks = False, []
        _live.discard(self)
        for sound in {id(s): s for s in (self._original, *self._pitched.values()) if s is not None}.values():
            sound.stop()
        self._channel = None
        self._paused = False

    def pause(self) -> None:
        """Pausa el sonido; ``play()`` lo reanuda donde se quedó."""
        if self.is_playing():
            if self._kind == "stream":
                pygame.mixer.music.pause()
            else:
                assert self._channel is not None
                self._channel.pause()
            self._paused = True

    def is_playing(self) -> bool:
        """``True`` mientras suena (no en pausa ni terminado)."""
        if self._kind == "stream":
            return _music is self and not self._paused and bool(pygame.mixer.music.get_busy())
        if self._paused or self._channel is None:
            return False
        if self._live:
            # Al pasar de un trozo al siguiente, el hilo de sonido deja el canal libre un instante:
            # preguntarle al canal daría False sin que se corte nada. _feed lo rearranca si se vacía.
            return True
        return bool(self._channel.get_busy()) and self._channel.get_sound() is self._sound

    def set_pan(self, pan: float) -> None:
        """De dónde viene el sonido: -1 izquierda, 0 centro, 1 derecha (desde 0.10, D-069).

        Se aplica ya si está sonando y en cada ``play()``. Las fuentes
        ``"stream"`` no tienen paneo.
        """
        if isinstance(pan, bool) or not isinstance(pan, (int, float)):
            raise TypeError(f"set_pan espera un número entre -1 y 1, no {type(pan).__name__}.")
        if not -1.0 <= pan <= 1.0:
            raise ValueError(f"set_pan espera un valor entre -1 (izquierda) y 1 (derecha); se recibió {pan}.")
        self._only_static("set_pan")
        self._pan = float(pan)
        self._apply_pan()

    def get_pan(self) -> float:
        return self._pan

    def set_pitch(self, pitch: float) -> None:
        """Tono: 1 normal, 2 una octava más agudo (y la mitad de largo), 0,5 más grave (desde 0.10, D-069).

        De 0,25 a 4. En un bucle (``set_looping(True)``) cambia mientras suena,
        y se puede llamar en cada fotograma: un motor que sube de vueltas
        (desde 0.13, D-077). En un sonido suelto se aplica en el siguiente
        ``play()`` y prepara una copia (unos milisegundos con un efecto corto):
        hazlo en ``load()``; se guardan los 8 últimos tonos. Las fuentes
        ``"stream"`` no cambian de tono.
        """
        if isinstance(pitch, bool) or not isinstance(pitch, (int, float)):
            raise TypeError(f"set_pitch espera un número, no {type(pitch).__name__}.")
        low, high = PITCH_RANGE
        if not low <= pitch <= high:
            raise ValueError(f"set_pitch espera un valor entre {low} y {high}; se recibió {pitch}.")
        self._only_static("set_pitch")
        self._pitch = float(pitch)
        if self._original is None:
            return
        if self._looping:  # el tono se aplica en cada trozo; el primero distinto de 1 pasa a trozos
            if self._pitch != 1.0 and not self._live and self.is_playing():
                self.play()
            return
        self._sound = self._prepared()

    def _prepared(self) -> pygame.mixer.Sound:
        """El sonido con el tono actual, guardando los últimos."""
        if self._pitch == 1.0:
            return self._original
        key = round(self._pitch, 3)
        sound = self._pitched.get(key)
        if sound is None:
            sound = self._pitched[key] = _resample(self._original, key)
            while len(self._pitched) > PITCH_CACHE:
                self._pitched.popitem(last=False)
        else:
            self._pitched.move_to_end(key)
        return sound

    def get_pitch(self) -> float:
        return self._pitch

    def _only_static(self, name: str) -> None:
        if self._kind == "stream":
            raise ValueError(f"{name} no sirve en una fuente \"stream\" (la música); cárgala con kind=\"static\".")

    def _apply_pan(self) -> None:
        if self._channel is not None and self._kind == "static":
            # Al centro, los dos lados a tope; hacia un lado, el otro se apaga.
            self._channel.set_volume(min(1.0, 1.0 - self._pan), min(1.0, 1.0 + self._pan))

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
        """Duración en segundos (con el tono actual); 0.0 en modo silencioso.

        En una fuente ``"stream"`` lee el archivo entero la primera vez.
        """
        if self._kind == "stream":
            if not self._audible:
                return 0.0
            if self._duration is None:
                self._duration = pygame.mixer.Sound(str(self.path)).get_length()
            return self._duration
        if self._sound is None:
            return 0.0
        if self._looping:
            return self._original.get_length() / self._pitch
        return self._sound.get_length()

    def _apply_volume(self) -> None:
        if self._kind == "stream":
            if _music is self:
                pygame.mixer.music.set_volume(self._volume * _master)
            return
        if self._sound is not None:
            self._sound.set_volume(self._volume * _master)
        for chunk in self._chunks:
            chunk.set_volume(self._volume * _master)
        self._apply_pan()

    def __repr__(self) -> str:
        mode = "" if self._sound is not None else ", silencioso"
        return f"Source({str(self.path)!r}{mode})"


def is_available() -> bool:
    """``True`` si hay salida de audio; si no, los sonidos son silenciosos."""
    return _running and pygame.mixer.get_init() is not None


def _resample(sound: pygame.mixer.Sound, pitch: float) -> pygame.mixer.Sound:
    """Copia de ``sound`` con otro tono: se leen sus muestras a otra velocidad, como una cinta."""
    _, size, channels = pygame.mixer.get_init()
    kind = _SAMPLE_TYPES.get(size)
    if kind is None:  # formato raro del mezclador: se queda con su tono
        return sound
    samples = array.array(kind, sound.get_raw())
    frames = len(samples) // channels
    picks = [int(i * pitch) * channels for i in range(int(frames / pitch))]
    if channels == 1:
        out = array.array(kind, [samples[j] for j in picks])
    else:
        out = array.array(kind, [samples[j + c] for j in picks for c in range(channels)])
    return pygame.mixer.Sound(buffer=out.tobytes())


def new_source(path: PathLike, kind: str = "static") -> Source:
    """Carga un sonido (WAV u OGG) relativo a la carpeta del juego.

    ``kind`` (desde 0.10, D-069): ``"static"`` lo carga entero en memoria
    (efectos); ``"stream"`` lo va leyendo mientras suena (música larga). Solo
    suena una fuente ``"stream"`` a la vez: tocar otra para la anterior.

    Si el archivo no existe, el error
    muestra la ruta pedida y la carpeta del juego.
    """
    if not isinstance(kind, str):
        raise TypeError(f"kind es texto, \"static\" o \"stream\"; se recibió {kind!r}.")
    if kind not in KINDS:
        raise ValueError(f"kind desconocido: {kind!r}; usa \"static\" (efectos) o \"stream\" (música).")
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
    if kind == "stream":
        source = Source(None, resolved, "stream", audible=is_available())
        _sources.add(source)
        return source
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


def _feed() -> None:
    """Prepara el trozo siguiente de cada bucle con tono; el motor la llama en cada fotograma."""
    for source in list(_live):
        source._feed()


def _open(root: Path) -> None:
    global _running, _root, _master, _music
    _running, _root, _master, _music = True, root, 1.0, None
    _sources.clear()


def _close() -> None:
    global _running, _music
    stop()
    _live.clear()
    _music = None
    # El mezclador se cierra con la ventana: los sonidos que el juego aún
    # guarde pasan a ser silenciosos en lugar de fallar si se vuelven a usar.
    for source in list(_sources):
        source._sound = source._original = source._channel = None
        source._pitched.clear()
        source._audible = False
    _sources.clear()
    _running = False
