"""Genera los efectos de sonido originales de Guardianes del Reino Antiguo.

Solo usa la biblioteca estándar (``wave``, ``math``, ``random``); el resultado
es siempre el mismo. Desde la raíz del repositorio::

    python games/guardianes/sounds/hacer_sonidos.py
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
    save("espada", mix(noise(0.05, 0.3, seed=3), clang(0.35, 880, 0.35)))       # la Guerrera golpea
    save("rayo", mix(noise(0.45, 0.45, seed=7), sweep(0.45, 1600, 200, 0.18)))  # Tormenta y ataque del Mago
    save("flecha", mix(noise(0.18, 0.25, seed=11), sweep(0.18, 500, 1400, 0.1, square=False)))
    save("golpe", mix(noise(0.06, 0.4, seed=17), sweep(0.08, 180, 70, 0.3)))    # alguien recibe daño
    save("derribo", mix(sweep(0.6, 520, 60, 0.25), noise(0.5, 0.3, seed=19)))
    save("guardia", mix(clang(0.5, 330, 0.35), sweep(0.2, 300, 600, 0.08)))
    save("defensa", sweep(0.15, 260, 420, 0.14))
    save("mover", sweep(0.03, 900, 900, 0.08))                                  # cursor del menú
    save("aceptar", notes((660, 990), 0.05, 0.14))
    save("volver", notes((520, 390), 0.05, 0.12))
    save("victoria", notes((392, 523, 659, 784, 659, 1047), 0.13, 0.2))
    print("Sonidos generados en", HERE)
