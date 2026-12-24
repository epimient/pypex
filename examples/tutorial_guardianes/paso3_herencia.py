"""Tutorial de Guardianes, paso 3: herencia y polimorfismo.

Tres subclases de Personaje; cada una calcula su daño a su manera.
Espacio: ataca el siguiente guardián del bando que tiene el turno. R: otra vez.
"""

import pypex as px


class Personaje:
    def __init__(self, nombre, vida, ataque, defensa):
        self.nombre = nombre
        self.vida_max = min(vida, 100)
        self.ataque = ataque
        self.defensa = defensa
        self._vida = self.vida_max

    @property
    def vida(self):
        return self._vida

    @vida.setter
    def vida(self, valor):
        self._vida = max(0, min(self.vida_max, round(valor)))

    @property
    def vivo(self):
        return self._vida > 0

    def daño_contra(self, objetivo):
        """La regla general; cada subclase la cambia a su manera."""
        return max(5, self.ataque - objetivo.defensa)

    def atacar(self, objetivo):
        antes = objetivo.vida
        objetivo.vida -= self.daño_contra(objetivo)  # polimorfismo: ¿qué daño_contra? el de su clase
        return antes - objetivo.vida


class Guerrera(Personaje):
    def __init__(self):
        super().__init__("Guerrera", 100, 28, 22)

    def daño_contra(self, objetivo):
        return super().daño_contra(objetivo) * 1.2  # la regla general, un 20 % más


class Mago(Personaje):
    def __init__(self):
        super().__init__("Mago", 70, 22, 8)

    def daño_contra(self, objetivo):
        return self.ataque  # ignora la defensa


class Arquera(Personaje):
    def __init__(self):
        super().__init__("Arquera", 80, 20, 12)

    def daño_contra(self, objetivo):
        daño = super().daño_contra(objetivo)
        return daño * 2 if self.ataque > objetivo.defensa else daño


SITIOS = [(206, 244), (132, 204), (66, 250)]


def load():
    global imagenes, cuadros
    px.window.set_scale(2)
    imagenes = {(n, b): px.graphics.new_sprite(f"assets/{n.lower()}_{b}.png")
                for n in ("Guerrera", "Mago", "Arquera") for b in ("luz", "sombra")}
    cuadros = [px.graphics.new_quad(32 * i, 0, 32, 32) for i in range(4)]
    empezar()


def empezar():
    global bandos, turno, siguiente, mensaje
    bandos = [[Guerrera(), Mago(), Arquera()], [Guerrera(), Mago(), Arquera()]]
    turno = 0             # 0: Luz, 1: Sombra
    siguiente = [0, 0]    # a quién le toca en cada bando
    mensaje = "Espacio: siguiente ataque · R: otra vez"


def keypressed(key):
    global turno, mensaje
    if key == "r":
        empezar()
    elif key == "space":
        mios, suyos = bandos[turno], bandos[1 - turno]
        vivos = [p for p in mios if p.vivo]
        enemigos = [p for p in suyos if p.vivo]
        if not vivos or not enemigos:
            mensaje = "El combate ha terminado. R: otra vez"
            return
        atacante = vivos[siguiente[turno] % len(vivos)]
        siguiente[turno] += 1
        objetivo = enemigos[0]
        daño = atacante.atacar(objetivo)  # la misma línea para las tres clases
        mensaje = f"{atacante.nombre} ({type(atacante).__name__}) ataca a {objetivo.nombre}: −{daño}"
        turno = 1 - turno


def dibujar(p, lado, i):
    x, y = SITIOS[i]
    x = x if lado == 0 else 640 - x
    imagen = imagenes[p.nombre, ("luz", "sombra")[lado]]
    px.graphics.draw(imagen, x, y, quad=cuadros[0 if p.vivo else 3], flip_x=lado == 1, scale_x=2,
                     origin_x=16, origin_y=32)
    px.graphics.set_color(1, 1, 1)
    px.graphics.printf(f"{p.nombre} {p.vida}", x - 50, y - 92, 100, "center")
    px.graphics.set_color(0.2, 0.2, 0.25)
    px.graphics.rectangle("fill", x - 25, y - 78, 50, 5)
    px.graphics.set_color(0.35, 0.85, 0.4)
    px.graphics.rectangle("fill", x - 25, y - 78, 50 * p.vida / p.vida_max, 5)


def draw():
    px.graphics.set_background_color(0.16, 0.13, 0.22)
    for lado, bando in enumerate(bandos):
        for i, p in enumerate(bando):
            dibujar(p, lado, i)
    px.graphics.set_color(1, 1, 1)
    px.graphics.printf(f"Turno de {('Luz', 'Sombra')[turno]}", 0, 20, 640, "center")
    px.graphics.printf(mensaje, 0, 300, 640, "center")


px.run("Guardianes, paso 3", 640, 360)
