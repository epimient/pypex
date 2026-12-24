"""Guardianes del Reino Antiguo: dos bandos de tres guardianes, por turnos.

Un juego de ejemplo de PyPex escrito con clases (DISENO.md). Las reglas están en
``personajes.py``, ``combate.py`` y ``jugadores.py``, sin PyPex; las pantallas,
en ``escenas.py``. Desde la raíz del repositorio::

    pypex run games/guardianes
"""

import pypex as px

import escenas


def load():
    px.window.set_scale(2)  # 1280×720 y nítida; las coordenadas siguen siendo 640×360
    # La palanca de cada mando hace lo mismo que su cruceta (ver actionpressed).
    for mando in (1, 2):
        for direccion, eje in (("up", "lefty-"), ("down", "lefty+"), ("left", "leftx-"), ("right", "leftx+")):
            px.input.bind(f"{mando}:{direccion}", f"pad{mando}:{eje}")
    escenas.cargar()
    px.scene.switch(escenas.Portada())


def actionpressed(action):
    mando, direccion = action.split(":")
    px.scene.current().gamepadpressed(int(mando), "dp" + direccion)


def keypressed(key):
    if key == "f11":
        px.window.set_fullscreen(not px.window.get_fullscreen())


if __name__ == "__main__":
    px.run("Guardianes del Reino Antiguo", escenas.ANCHO, escenas.ALTO)
