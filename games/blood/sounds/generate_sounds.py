"""Genera los sonidos y la música originales de The Blood Hunt.

Solo usa la biblioteca estándar (``wave``, ``math``, ``random``); el resultado
es siempre el mismo. Desde la raíz del repositorio::

    python games/blood/sounds/generate_sounds.py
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
        output.writeframes(b"".join(struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767)) for s in samples))


def sweep(seconds, start_hz, end_hz, volume, square=False, fade=2):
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


def noise(seconds, volume, seed, smooth=0.5, rise=0.0):
    """Ruido que se apaga; ``smooth`` cerca de 1 lo hace más grave, ``rise`` le da un ataque."""
    rng = random.Random(seed)
    total = int(seconds * RATE)
    value = 0.0
    for i in range(total):
        t = i / total
        value = value * smooth + rng.uniform(-1, 1) * (1 - smooth)
        attack = min(1.0, t / rise) if rise else 1.0
        yield value * volume * attack * (1 - t) ** 2


def bell(seconds, hz, volume):
    """Campana: los parciales de una campana de iglesia, cada uno con su caída."""
    total = int(seconds * RATE)
    partials = ((0.5, 0.6, 1.2), (1.0, 1.0, 2.0), (1.19, 0.5, 2.6), (1.5, 0.35, 3.2), (2.0, 0.4, 3.8),
                (2.51, 0.2, 5.0), (3.0, 0.15, 6.0))  # (×hz, fuerza, caída)
    for i in range(total):
        t = i / RATE
        value = sum(s * math.sin(2 * math.pi * hz * r * t) * math.exp(-d * t) for r, s, d in partials)
        yield value * volume / 3.2 * min(1.0, t / 0.004)


def organ(seconds, hz_list, volume, attack=0.12, release=0.3):
    """Acorde de órgano: cada nota con su octava y su quinta, que entra y sale suave."""
    total = int(seconds * RATE)
    for i in range(total):
        t = i / RATE
        envelope = min(1.0, t / attack, (seconds - t) / release)
        value = 0.0
        for hz in hz_list:
            w = 2 * math.pi * hz * t
            value += math.sin(w) + 0.45 * math.sin(2 * w) + 0.25 * math.sin(3 * w) + 0.12 * math.sin(4 * w)
        yield value * volume * envelope / (len(hz_list) * 1.8)


def mix(*parts):
    """Suma varias señales; la más larga marca la duración."""
    parts = [list(p) for p in parts]
    length = max(len(p) for p in parts)
    return [max(-1.0, min(1.0, sum(p[i] for p in parts if i < len(p)))) for i in range(length)]


def silence(seconds):
    return [0.0] * int(seconds * RATE)


def music():
    """Dieciséis segundos en re menor (re menor, si bemol, sol menor, la): órgano, bajo
    que late como un corazón y una melodía lenta de campanillas. Se repite sin corte."""
    chords = [(147, 175, 220), (117, 147, 175), (98, 117, 147), (110, 139, 165)]
    bass = [73, 58, 49, 55]
    melody = [(587, 0.0), (698, 1.0), (659, 2.0), (587, 3.0), (466, 4.0), (523, 5.5), (587, 6.0),
              (440, 8.0), (466, 9.0), (392, 10.0), (440, 12.0), (554, 13.0), (587, 14.5)]
    pad = []
    for chord in chords:
        pad += list(organ(4.0, chord, 0.32))
    pulse = []
    for hz in bass:
        for _ in range(4):  # latido: dos golpes, uno fuerte y uno débil
            pulse += list(sweep(0.18, hz * 1.4, hz, 0.5, fade=3)) + silence(0.12)
            pulse += list(sweep(0.14, hz * 1.3, hz, 0.28, fade=3)) + silence(0.56)
    voice = silence(16.0)
    for hz, start in melody:
        for i, s in enumerate(bell(1.6, hz, 0.1)):
            j = int(start * RATE) + i
            voice[j % len(voice)] += s  # lo que pasa del final suena al empezar: el bucle no corta
    return mix(pad, pulse, voice)


if __name__ == "__main__":
    save("slash", mix(noise(0.16, 1.0, seed=3, smooth=0.3, rise=0.35), sweep(0.16, 900, 300, 0.05)))
    save("bolt", mix(sweep(0.09, 180, 110, 0.4, square=True, fade=4), noise(0.2, 0.25, seed=7, smooth=0.2, rise=0.3)))
    save("hit", mix(noise(0.08, 0.5, seed=11, smooth=0.75), sweep(0.08, 160, 70, 0.35)))
    save("kill", mix(noise(0.22, 0.55, seed=19, smooth=0.85), sweep(0.2, 120, 45, 0.35)))
    save("heavy", mix(noise(0.35, 0.6, seed=23, smooth=0.9), sweep(0.4, 90, 30, 0.6)))
    save("hurt", mix(sweep(0.25, 220, 90, 0.35, square=True), noise(0.2, 0.3, seed=29, smooth=0.6)))
    save("dodge", noise(0.22, 0.45, seed=31, smooth=0.2, rise=0.5))
    save("gem", list(sweep(0.08, 1568, 1568, 0.12, fade=3)) + list(sweep(0.12, 2093, 2093, 0.1, fade=3)))
    save("reload", list(noise(0.03, 0.5, seed=37, smooth=0.1)) + silence(0.12) + list(noise(0.04, 0.6, seed=41, smooth=0.1)))
    save("levelup", mix(*[[0.0] * int(i * 0.09 * RATE) + list(bell(1.2, hz, 0.35))
                          for i, hz in enumerate((294, 349, 440, 587))]))
    save("announce", list(bell(1.8, 440, 0.5)))
    save("toll", mix(bell(3.5, 110, 0.75), bell(3.5, 165, 0.25)))
    save("death", mix(bell(3.0, 98, 0.6), sweep(1.2, 200, 40, 0.3), noise(1.0, 0.25, seed=43, smooth=0.9)))
    save("music", music())
    print("Sonidos generados en", HERE)
