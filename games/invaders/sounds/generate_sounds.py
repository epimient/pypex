"""Genera los tres efectos de sonido originales de Invasores de PyPex.

Solo usa la biblioteca estándar (``wave``, ``math``, ``random``); el resultado
es siempre el mismo. Desde la raíz del repositorio::

    python games/invaders/sounds/generate_sounds.py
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


def sweep(seconds, start_hz, end_hz, volume, square=True):
    """Tono que cambia de frecuencia y se apaga poco a poco."""
    total = int(seconds * RATE)
    phase = 0.0
    for i in range(total):
        t = i / total
        phase += (start_hz + (end_hz - start_hz) * t) / RATE
        wave_value = math.sin(2 * math.pi * phase)
        if square:
            wave_value = 1.0 if wave_value >= 0 else -1.0
        yield wave_value * volume * (1 - t) ** 2


def noise(seconds, volume, seed):
    """Ruido que se apaga: una explosión sencilla."""
    rng = random.Random(seed)
    total = int(seconds * RATE)
    value = 0.0
    for i in range(total):
        value = value * 0.6 + rng.uniform(-1, 1) * 0.4  # suaviza el ruido
        yield value * volume * (1 - i / total) ** 3


if __name__ == "__main__":
    save("shoot", sweep(0.12, 1200, 400, 0.25))
    save("explosion", noise(0.35, 0.6, seed=7))
    save("hit", sweep(0.45, 300, 60, 0.35))
    print("Sonidos generados en", HERE)
