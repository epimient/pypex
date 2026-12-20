"""Genera los doce sonidos originales de Polvareda.

Solo usa la biblioteca estándar (``wave``, ``math``, ``random``); el resultado
es siempre el mismo. Desde la raíz del repositorio::

    python games/motocross/sounds/generate_sounds.py
"""

import math
import random
import struct
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
RATE = 22050


def save(name, samples):
    with wave.open(str(HERE / f"{name}.wav"), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(RATE)
        output.writeframes(b"".join(struct.pack("<h", int(s * 32767)) for s in samples))


def sweep(seconds, start_hz, end_hz, volume, square=True, fade=2):
    """Tono que cambia de frecuencia y se apaga poco a poco."""
    total = int(seconds * RATE)
    phase = 0.0
    for i in range(total):
        t = i / total
        phase += (start_hz + (end_hz - start_hz) * t) / RATE
        value = math.sin(2 * math.pi * phase)
        if square:
            value = 1.0 if value >= 0 else -1.0
        yield value * volume * (1 - t) ** fade


def notes(hz_list, seconds_each, volume):
    """Notas seguidas, cada una con su pequeño final suave."""
    for hz in hz_list:
        yield from sweep(seconds_each, hz, hz, volume, fade=1)


def noise(seconds, volume, seed):
    """Ruido que se apaga."""
    rng = random.Random(seed)
    total = int(seconds * RATE)
    value = 0.0
    for i in range(total):
        value = value * 0.5 + rng.uniform(-1, 1) * 0.5
        yield value * volume * (1 - i / total) ** 3


def mix(*parts):
    """Suma varias señales; la más larga marca la duración."""
    parts = [list(p) for p in parts]
    length = max(len(p) for p in parts)
    return [max(-1.0, min(1.0, sum(p[i] for p in parts if i < len(p)))) for i in range(length)]


def engine(hz, volume):
    """Motor de medio segundo que se repite sin saltos: caben periodos enteros."""
    total = RATE // 2
    for i in range(total):
        t = i / RATE
        beat = 0.65 + 0.35 * math.sin(2 * math.pi * hz / 2 * t)
        wave_ = sum(math.sin(2 * math.pi * hz * n * t) / n for n in (1, 2, 3, 4, 6))
        yield max(-1.0, min(1.0, wave_ * beat * volume))


if __name__ == "__main__":
    for number, hz in enumerate((44, 64, 88, 116), start=1):
        save(f"engine{number}", engine(hz, 0.3))
    save("beep", sweep(0.15, 440, 440, 0.3, square=False, fade=1))
    save("go", sweep(0.45, 880, 880, 0.3, square=False, fade=1))
    save("jump", sweep(0.16, 180, 420, 0.28, square=False))
    save("clean", notes((784, 1047), 0.06, 0.2))
    save("land", mix(noise(0.14, 0.4, seed=4), sweep(0.14, 120, 50, 0.4, square=False)))
    save("crash", mix(noise(0.5, 0.6, seed=8), sweep(0.4, 200, 40, 0.3, square=False)))
    save("flip", notes((659, 880, 1319), 0.07, 0.22))
    save("finish", notes((523, 659, 784, 1047, 784, 1047), 0.12, 0.22))
    print("Sonidos generados en", HERE)
