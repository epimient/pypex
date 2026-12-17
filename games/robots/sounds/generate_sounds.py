"""Genera los diez efectos de sonido originales de Noche de titanes.

Solo usa la biblioteca estándar (``wave``, ``math``, ``random``); el resultado
es siempre el mismo. Desde la raíz del repositorio::

    python games/robots/sounds/generate_sounds.py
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


def clang(seconds, hz, volume):
    """Golpe de chapa: tonos que no son armónicos entre sí y se apagan a ritmos distintos."""
    total = int(seconds * RATE)
    partials = ((1.0, 1.0, 9), (2.76, 0.6, 14), (5.4, 0.35, 22), (8.93, 0.2, 30))  # (×hz, fuerza, caída)
    for i in range(total):
        t = i / RATE
        value = sum(strength * math.sin(2 * math.pi * hz * ratio * t) * math.exp(-decay * t)
                    for ratio, strength, decay in partials)
        yield value * volume / 2.15


def mix(*parts):
    """Suma varias señales; la más larga marca la duración."""
    parts = [list(p) for p in parts]
    length = max(len(p) for p in parts)
    return [max(-1.0, min(1.0, sum(p[i] for p in parts if i < len(p)))) for i in range(length)]


if __name__ == "__main__":
    save("jump", sweep(0.12, 300, 700, 0.18))
    save("punch", mix(noise(0.04, 0.35, seed=5), sweep(0.05, 220, 110, 0.2), clang(0.3, 610, 0.35)))
    save("smash", mix(noise(0.1, 0.5, seed=8), sweep(0.15, 160, 50, 0.3), clang(0.7, 330, 0.45)))
    save("ko", mix(sweep(0.5, 900, 80, 0.3), noise(0.5, 0.3, seed=13)))
    save("win", notes((392, 523, 659, 784, 1047), 0.12, 0.2))
    save("pickup", notes((660, 990), 0.06, 0.18))
    save("laser", sweep(0.14, 1400, 300, 0.16))
    save("boom", mix(noise(0.6, 0.55, seed=21), sweep(0.6, 120, 30, 0.4, square=False)))
    save("zap", mix(noise(0.25, 0.3, seed=34), sweep(0.25, 1800, 900, 0.15)))
    save("whoosh", mix(noise(0.3, 0.35, seed=55), sweep(0.3, 200, 600, 0.12, square=False)))
    print("Sonidos generados en", HERE)
