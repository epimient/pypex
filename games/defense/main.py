"""Fortín, el juego de defensa de torres de referencia de PyPex.

Coloca torres para que los enemigos no lleguen al castillo. Las torres son
obstáculos: al poner una, los enemigos buscan otro camino, pero nunca se puede
cerrar el paso del todo. Diseño en docs/diseno-defensa.md.

Desde 0.5 está organizado en escenas (docs/tutorial/escenas.md):

    main.py           arranca: carga los recursos y abre el título
    datos.py          medidas y reglas que no cambian
    recursos.py       imágenes, sonidos y fuentes, compartidos
    estado.py         lo que comparten las escenas: puntos y mapa actual
    interfaz.py       botones y pantallas con velo
    titulo.py         escena del título
    partida.py        escena de la partida: mapa, torres, enemigos, oleadas
    pausa.py          escena de pausa, encima de la partida
    mapa_superado.py  escena «¡Mapa superado!», encima de la partida
    resultado.py      escena de victoria o derrota, encima de la partida

El mismo juego en un solo archivo es el paso 7 del tutorial:
examples/tutorial_fortin/paso7_juego.py.

Uso::

    python games/defense/main.py      # o: pypex run games/defense
"""

import pypex as px
import recursos
import titulo
from datos import HEIGHT, WIDTH


def load():
    recursos.load()
    px.scene.switch(titulo)


if __name__ == "__main__":
    px.run("Fortín", WIDTH, HEIGHT)
