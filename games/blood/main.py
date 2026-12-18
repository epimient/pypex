"""The Blood Hunt — La última cacería.

Un cazador de la Orden del Último Sol contra hordas de vampiros que no se
acaban. No se gana: se resiste, se encadenan rachas y se deja el nombre en el
Salón de los Cazadores. Diseño completo en THE_BLOOD_HUNT_DOCUMENTO_MAESTRO.md.

Organizado en escenas (como Fortín):

    main.py        arranca: ajustes, recursos y menú
    datos.py       cifras y textos del documento: bestiario, rachas, títulos
    reglas.py      reglas sin dibujo: rachas, puntos, horda, mejoras, narrador
    registro.py    el Salón: guardar y ordenar las cacerías (px.save)
    estado.py      nombre y ajustes compartidos
    recursos.py    imágenes, sonidos y fuentes
    interfaz.py    marcos, textos y menús góticos
    mundo.py       Black Hollow: mapa, choques y luces
    caceria.py     la partida
    mejora.py      subida de nivel, encima de la partida
    pausa.py       pausa, encima de la partida
    resultado.py   resultado al morir, encima de la partida
    titulo.py      menú, nombre y escenario
    salon.py       clasificaciones e historial
    archivo.py     bestiario y arsenal
    opciones.py    pantalla, sonido y accesibilidad

Uso::

    python games/blood/main.py      # o: pypex run games/blood
"""

import pypex as px

import caceria
import estado
import recursos
import titulo
from datos import WIDTH, HEIGHT


def load():
    px.window.set_scale(2)
    px.graphics.set_background_color(0.035, 0.043, 0.07)
    estado.load_settings()
    px.window.set_fullscreen(estado.settings["fullscreen"])
    recursos.load()
    px.scene.switch(titulo)


def keypressed(key):
    if key == "f11":
        estado.set_fullscreen(not px.window.get_fullscreen())


stick = None  # dirección en que está empujada la palanca izquierda en los menús


def update(dt):
    """En los menús, la palanca izquierda hace lo mismo que la cruceta (un paso por empujón)."""
    global stick
    scene = px.scene.current()
    x, y = px.gamepad.get_axis("leftx"), px.gamepad.get_axis("lefty")
    pushed = None
    if abs(y) > 0.6 and abs(y) >= abs(x):
        pushed = "dpdown" if y > 0 else "dpup"
    elif abs(x) > 0.6:
        pushed = "dpright" if x > 0 else "dpleft"
    if pushed and pushed != stick and scene is not caceria and hasattr(scene, "gamepadpressed"):
        scene.gamepadpressed(1, pushed)
    stick = pushed


if __name__ == "__main__":
    px.run("The Blood Hunt", WIDTH, HEIGHT)
