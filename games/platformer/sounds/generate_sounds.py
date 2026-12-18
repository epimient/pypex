"""Genera los cinco efectos de sonido originales de Brinco.

Solo usa la biblioteca estándar (``wave``, ``math``, ``random``); el resultado
es siempre el mismo. Desde la raíz del repositorio::

    python games/platformer/sounds/generate_sounds.py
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


def tone(seconds, hz, volume, wave_shape="square"):
    """Una nota con un ataque y un final cortos, para la música."""
    total = int(seconds * RATE)
    for i in range(total):
        phase = (i * hz / RATE) % 1.0
        if wave_shape == "square":
            value = 1.0 if phase < 0.5 else -1.0
        else:  # triangle: más suave, para el bajo
            value = 4 * abs(phase - 0.5) - 1
        envelope = min(1.0, i / (0.005 * RATE), (total - i) / (0.03 * RATE))
        yield value * volume * envelope


def music():
    """Ocho compases alegres en do mayor (do, la menor, fa, sol), 8 s, que se repiten sin corte."""
    beat = 0.25  # corcheas a 120 pulsos por minuto
    note = {"-": 0, "C4": 262, "D4": 294, "E4": 330, "G4": 392, "A4": 440, "C5": 523, "D5": 587,
            "E5": 659, "G5": 784, "A5": 880, "C3": 131, "F3": 175, "G3": 196, "A2": 110}
    melody = ("E5 G5 A5 G5 E5 D5 C5 D5  E5 E5 G5 E5 D5 - C5 -  A4 C5 D5 C5 A4 G4 A4 C5  D5 E5 D5 C5 A4 - G4 -"
              "  E5 G5 A5 G5 E5 D5 C5 D5  E5 G5 A5 C5 D5 - E5 -  D5 C5 A4 C5 D5 E5 D5 C5  C5 - G4 - C5 - - -").split()
    bass = "C3 C3 A2 A2 F3 F3 G3 G3 C3 C3 A2 A2 F3 F3 G3 C3".split()  # una nota cada dos pulsos
    lead = [s for name in melody for s in (tone(beat, note[name], 0.09) if note[name] else [0.0] * int(beat * RATE))]
    low = [s for name in bass for s in tone(4 * beat, note[name], 0.16, "triangle")]
    return mix(lead, low)


if __name__ == "__main__":
    save("jump", sweep(0.16, 330, 760, 0.2))
    save("coin", notes((990, 1480), 0.07, 0.18))
    save("stomp", mix(sweep(0.14, 420, 110, 0.25), noise(0.1, 0.3, seed=3)))
    save("hit", sweep(0.45, 520, 70, 0.3))
    save("flag", notes((523, 659, 784, 1047), 0.11, 0.2))
    save("music", music())
    print("Sonidos generados en", HERE)
