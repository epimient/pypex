"""Escena «¡Mapa superado!»: se ve unos segundos encima de la partida y pasa al siguiente."""

import estado
import interfaz
import partida
import pypex as px
from datos import MAP_DONE_TIME


def enter():
    global time
    time = 0.0


def update(dt):
    global time
    time += dt
    if time >= MAP_DONE_TIME:
        px.scene.switch(partida, estado.map_number + 1)


def draw():
    interfaz.screen(f"¡Mapa {estado.map_number} superado!", [f"Puntos: {estado.score}"])
