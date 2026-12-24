"""Tutorial de Guardianes, paso 1: una clase y dos objetos.

Espacio: la Guerrera ataca al Mago. Enter: el Mago ataca a la Guerrera. R: otra vez.
"""

import pypex as px


class Personaje:
    """El molde: todos los personajes tienen nombre, vida, ataque y defensa."""

    def __init__(self, nombre, vida, ataque, defensa):
        self.nombre = nombre
        self.vida = vida
        self.ataque = ataque
        self.defensa = defensa

    def atacar(self, objetivo):
        daño = max(5, self.ataque - objetivo.defensa)
        objetivo.vida -= daño
        return daño


def load():
    global imagenes, cuadro
    px.window.set_scale(2)
    imagenes = {"Guerrera": px.graphics.new_sprite("assets/guerrera_luz.png"),
                "Mago": px.graphics.new_sprite("assets/mago_sombra.png")}
    cuadro = px.graphics.new_quad(0, 0, 32, 32)
    empezar()


def empezar():
    global guerrera, mago, mensaje
    guerrera = Personaje("Guerrera", 100, 28, 22)  # dos objetos de la misma clase
    mago = Personaje("Mago", 70, 22, 8)
    mensaje = "Espacio: ataca la Guerrera · Enter: ataca el Mago · R: otra vez"


def keypressed(key):
    global mensaje
    if key == "space":
        mensaje = f"La Guerrera ataca al Mago: −{guerrera.atacar(mago)}"
    elif key == "return":
        mensaje = f"El Mago ataca a la Guerrera: −{mago.atacar(guerrera)}"
    elif key == "r":
        empezar()


def dibujar(p, x, girado):
    px.graphics.draw(imagenes[p.nombre], x, 230, quad=cuadro, flip_x=girado, scale_x=2, origin_x=16, origin_y=32)
    px.graphics.set_color(1, 1, 1)
    px.graphics.printf(f"{p.nombre}: {p.vida}", x - 60, 140, 120, "center")
    px.graphics.set_color(0.2, 0.2, 0.25)
    px.graphics.rectangle("fill", x - 30, 158, 60, 6)
    px.graphics.set_color(0.35, 0.85, 0.4)
    px.graphics.rectangle("fill", x - 30, 158, 60 * max(0, p.vida) / 100, 6)


def draw():
    px.graphics.set_background_color(0.16, 0.13, 0.22)
    dibujar(guerrera, 200, False)
    dibujar(mago, 440, True)
    px.graphics.set_color(1, 1, 1)
    px.graphics.printf(mensaje, 0, 300, 640, "center")


px.run("Guardianes, paso 1", 640, 360)
