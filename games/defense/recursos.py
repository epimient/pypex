"""Imágenes, sonidos y fuentes de Fortín: se cargan una vez y los usan todas las escenas.

``main.load()`` llama a ``recursos.load()``. Las escenas usan
``recursos.images``, nunca ``from recursos import images``: al importar, la
imagen aún no está cargada.
"""

import pypex as px


def load():
    global font, big_font, images, tiles, frames, sounds
    font = px.graphics.new_font(size=16)
    big_font = px.graphics.new_font(size=56)
    px.graphics.set_background_color(0.1, 0.1, 0.14)
    images = {name: px.graphics.new_sprite(f"assets/{name}.png") for name in (
        "grass", "rock", "water1", "water2", "exit", "castle", "ballesta", "bombarda",
        "caracol", "liebre", "jabali", "bolt", "ball")}
    # Qué imagen lleva cada carácter del mapa; las torres van encima de la hierba.
    tiles = {".": images["grass"], "#": images["rock"], "S": images["exit"],
             "C": images["castle"], "T": images["grass"], "~": images["water1"]}
    frames = [px.graphics.new_quad(0, 0, 24, 24), px.graphics.new_quad(24, 0, 24, 24)]
    sounds = {name: px.audio.new_source(f"sounds/{name}.wav")
              for name in ("place", "sell", "deny", "shoot", "boom", "castle", "wave")}
