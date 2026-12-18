"""Imágenes, sonidos y fuentes, cargados una vez y compartidos por las escenas."""

from pathlib import Path

import pypex as px

import estado

FIGURES = ("hunter_sword", "hunter_crossbow", "villager", "villager_woman", "monk", "crawler",
           "stalker", "flayed", "bat", "baron")
# Sonidos que se repiten mucho: varias copias con tonos distintos, para que
# suenen a la vez y no siempre igual (PyPex 0.10, set_pitch).
VARIED = {"hit": (0.85, 1.0, 1.15), "kill": (0.8, 0.95, 1.1, 1.25), "slash": (0.92, 1.05),
          "bolt": (0.95, 1.08), "gem": (1.0, 1.12, 1.26)}
SINGLE = ("heavy", "hurt", "dodge", "reload", "levelup", "announce", "toll", "death")

images = {}
strips = {}  # (figura, acción, dirección) → fotogramas de ANIM
ANIM = "assets/anim"  # relativa al juego (las pruebas ponen otra)
sounds = {}
music = None
fonts = {}
_turn = {}


def load():
    global music
    fonts.clear()  # las de una ejecución anterior ya no valen
    for name in FIGURES:
        images[name] = px.graphics.new_sprite(f"assets/{name}.png")
        images[name + "_flash"] = px.graphics.new_sprite(f"assets/{name}_flash.png")
    load_strips()
    for name in ("slash", "bolt", "light", "portrait", "icon_sword", "icon_crossbow", "icon_skull", "title"):
        images[name] = px.graphics.new_sprite(f"assets/{name}.png")
    for name, pitches in VARIED.items():
        sounds[name] = []
        for pitch in pitches:
            source = px.audio.new_source(f"sounds/{name}.wav")
            source.set_pitch(pitch)
            sounds[name].append(source)
    for name in SINGLE:
        sounds[name] = [px.audio.new_source(f"sounds/{name}.wav")]
    music = px.audio.new_source("sounds/music.wav", "stream")
    music.set_looping(True)
    apply_volume()


def load_strips():
    """Tiras ``<figura>_<acción>_<dirección>_<n>.png``: n fotogramas iguales en fila."""
    strips.clear()
    folder = Path(__file__).resolve().parent / ANIM
    for path in sorted(folder.glob("*.png")) if folder.is_dir() else ():
        if path.stem.endswith("_flash"):
            continue
        figure, action, direction, count = path.stem.rsplit("_", 3)
        image = px.graphics.new_sprite(f"{ANIM}/{path.name}")
        width, count = image.width // int(count), int(count)
        strips[(figure, action, direction)] = {
            "image": image, "flash": px.graphics.new_sprite(f"{ANIM}/{path.stem}_flash.png"),
            "quads": [px.graphics.new_quad(i * width, 0, width, image.height) for i in range(count)],
            "width": width, "height": image.height}


def apply_volume():
    for copies in sounds.values():
        for source in copies:
            source.set_volume(estado.settings["effects"])
    music.set_volume(estado.settings["music"] * 0.7)


def play(name, pan=0.0):
    """Toca la siguiente copia de ese sonido, del lado indicado (-1 izquierda, 1 derecha)."""
    copies = sounds[name]
    turn = _turn.get(name, 0)
    _turn[name] = turn + 1
    source = copies[turn % len(copies)]
    source.set_pan(max(-0.8, min(0.8, pan)))
    source.play()


def font(size):
    """Pone la letra de ese tamaño; cada tamaño se prepara la primera vez que se pide."""
    if size not in fonts:
        fonts[size] = px.graphics.new_font(size=size)
    px.graphics.set_font(fonts[size])
