"""Genera los siete efectos de sonido originales de Fortín.

Solo usa la biblioteca estándar; el resultado es siempre el mismo. Desde la
raíz del repositorio::

    python games/defense/sounds/generate_sounds.py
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


def notes(hz_list, seconds_each, volume, square=True):
    for hz in hz_list:
        yield from sweep(seconds_each, hz, hz, volume, square=square, fade=1)


def noise(seconds, volume, seed, smooth=0.5):
    """Ruido que se apaga; ``smooth`` alto lo hace más grave."""
    rng = random.Random(seed)
    total = int(seconds * RATE)
    value = 0.0
    for i in range(total):
        value = value * smooth + rng.uniform(-1, 1) * (1 - smooth)
        yield value * volume * (1 - i / total) ** 3


def mix(*parts):
    parts = [list(p) for p in parts]
    length = max(len(p) for p in parts)
    return [max(-1.0, min(1.0, sum(p[i] for p in parts if i < len(p)))) for i in range(length)]


if __name__ == "__main__":
    save("place", mix(sweep(0.09, 180, 120, 0.25), noise(0.06, 0.25, seed=1)))
    save("sell", notes((660, 440), 0.07, 0.15))
    save("deny", notes((150, 150), 0.08, 0.18))
    save("shoot", mix(sweep(0.08, 900, 300, 0.12, square=False), noise(0.04, 0.15, seed=2, smooth=0.2)))
    save("boom", mix(noise(0.45, 0.6, seed=3, smooth=0.85), sweep(0.3, 120, 40, 0.3, square=False)))
    save("castle", mix(sweep(0.3, 300, 90, 0.25), noise(0.2, 0.25, seed=4)))
    save("wave", notes((392, 523, 392, 523), 0.09, 0.15))
    print("Sonidos generados en", HERE)
