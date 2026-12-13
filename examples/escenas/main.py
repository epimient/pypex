"""Ejemplo de escenas de PyPex 0.5: título, partida, pausa y resultado.

Recoge todas las monedas que puedas en 20 segundos. Flechas para moverse,
Escape para pausar. Lo explica docs/tutorial/escenas.md.

Uso::

    pypex run examples/escenas      # o: python examples/escenas/main.py
"""

import pypex as px
import titulo


def load():
    px.scene.switch(titulo)


px.run("Escenas", 640, 480)
