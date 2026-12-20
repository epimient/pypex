"""Genera los siete efectos de sonido originales de Luciérnaga.

Solo usa la biblioteca estándar (``wave``, ``math``, ``random``); el resultado
es siempre el mismo. Desde la raíz del repositorio::

    python games/pinball/sounds/generate_sounds.py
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


if __name__ == "__main__":
    save("leaf", mix(noise(0.05, 0.3, seed=5), sweep(0.05, 220, 120, 0.2, square=False)))
    save("launch", sweep(0.3, 200, 900, 0.22, square=False))
    save("mushroom", mix(sweep(0.16, 520, 180, 0.3, square=False), sweep(0.05, 1040, 700, 0.12, square=False)))
    save("flower", notes((784, 1175), 0.09, 0.22))
    save("bramble", mix(noise(0.07, 0.3, seed=9), sweep(0.09, 330, 480, 0.2, square=False)))
    save("garden", notes((523, 659, 784, 988, 1175, 1568), 0.1, 0.22))
    save("lost", sweep(0.7, 440, 90, 0.25, square=False, fade=1))
    print("Sonidos generados en", HERE)
