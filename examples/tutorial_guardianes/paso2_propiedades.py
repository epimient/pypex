"""Tutorial de Guardianes, paso 2: encapsulamiento y propiedades.

La vida ya no baja de 0: un personaje sin vida cae y deja de atacar.
Espacio: la Guerrera ataca al Mago. Enter: el Mago ataca a la Guerrera. R: otra vez.
"""

import pypex as px


class Personaje:
    def __init__(self, nombre, vida, ataque, defensa):
        self.nombre = nombre
        self.vida_max = min(vida, 100)
        self.ataque = ataque
        self.defensa = defensa
        self._vida = self.vida_max  # con _: solo se cambia a través de la propiedad

    @property
    def vida(self):
        return self._vida

    @vida.setter
    def vida(self, valor):
        self._vida = max(0, min(self.vida_max, round(valor)))

    @property
    def vivo(self):  # solo de lectura: se calcula a partir de la vida
        return self._vida > 0

    def atacar(self, objetivo):
        antes = objetivo.vida
        objetivo.vida -= max(5, self.ataque - objetivo.defensa)  # pasa por el setter
        return antes - objetivo.vida


def load():
    global imagenes, cuadros
    px.window.set_scale(2)
    imagenes = {"Guerrera": px.graphics.new_sprite("assets/guerrera_luz.png"),
                "Mago": px.graphics.new_sprite("assets/mago_sombra.png")}
    cuadros = [px.graphics.new_quad(32 * i, 0, 32, 32) for i in range(4)]  # quieto, ataque, golpeado, derribado
    empezar()


def empezar():
    global guerrera, mago, mensaje
    guerrera = Personaje("Guerrera", 100, 28, 22)
    mago = Personaje("Mago", 70, 22, 8)
    mensaje = "Espacio: ataca la Guerrera · Enter: ataca el Mago · R: otra vez"


def intentar(atacante, objetivo):
    if not atacante.vivo or not objetivo.vivo:
        return "El combate ha terminado. R: otra vez"
    texto = f"{atacante.nombre} ataca a {objetivo.nombre}: −{atacante.atacar(objetivo)}"
    return texto + (". ¡Derribado!" if not objetivo.vivo else "")


def keypressed(key):
    global mensaje
    if key == "space":
        mensaje = intentar(guerrera, mago)
    elif key == "return":
        mensaje = intentar(mago, guerrera)
    elif key == "r":
        empezar()


def dibujar(p, x, girado):
    cuadro = cuadros[0 if p.vivo else 3]
    px.graphics.draw(imagenes[p.nombre], x, 230, quad=cuadro, flip_x=girado, scale_x=2, origin_x=16, origin_y=32)
    px.graphics.set_color(1, 1, 1)
    px.graphics.printf(f"{p.nombre}: {p.vida}/{p.vida_max}", x - 60, 140, 120, "center")
    px.graphics.set_color(0.2, 0.2, 0.25)
    px.graphics.rectangle("fill", x - 30, 158, 60, 6)
    px.graphics.set_color(0.35, 0.85, 0.4)
    px.graphics.rectangle("fill", x - 30, 158, 60 * p.vida / p.vida_max, 6)


def draw():
    px.graphics.set_background_color(0.16, 0.13, 0.22)
    dibujar(guerrera, 200, False)
    dibujar(mago, 440, True)
    px.graphics.set_color(1, 1, 1)
    px.graphics.printf(mensaje, 0, 300, 640, "center")


px.run("Guardianes, paso 2", 640, 360)
