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
    escenas.cargar()
    px.scene.switch(escenas.Portada())


def keypressed(key):
    if key == "f11":
        px.window.set_fullscreen(not px.window.get_fullscreen())


px.run("Guardianes del Reino Antiguo", escenas.ANCHO, escenas.ALTO)
