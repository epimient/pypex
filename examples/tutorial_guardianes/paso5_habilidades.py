"""Tutorial de Guardianes, paso 5: una clase abstracta y las habilidades.

Personaje no se puede crear: cada subclase trae su habilidad.
1, 2, 3: guardián · ← →: objetivo · A: atacar · H: habilidad · D: defender · R: otra vez.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass

import pypex as px


@dataclass
class Golpe:
    """Lo que pasó en un golpe, para contarlo en pantalla."""

    atacante: "Personaje"
    objetivo: "Personaje"
    daño: int
    derribado: bool


class Personaje(ABC):
    def __init__(self, nombre, vida, ataque, defensa):
        self.nombre = nombre
        self.vida_max = min(vida, 100)
        self.ataque = ataque
        self._defensa = defensa
        self._vida = self.vida_max
        self.recarga = 0
        self.defendiendo = False

    @property
    def vida(self):
        return self._vida

    @vida.setter
    def vida(self, valor):
        self._vida = max(0, min(self.vida_max, round(valor)))

    @property
    def defensa(self):
        return self._defensa

    @defensa.setter
    def defensa(self, valor):
        self._defensa = max(0, valor)  # la Flecha certera la baja, nunca por debajo de 0

    @property
    def vivo(self):
        return self._vida > 0

    def daño_contra(self, objetivo):
        return max(5, self.ataque - objetivo.defensa)

    def atacar(self, objetivo):
        return self.golpear(objetivo, self.daño_contra(objetivo))

    def golpear(self, objetivo, daño):
        hecho = objetivo.recibir(daño)
        return Golpe(self, objetivo, hecho, not objetivo.vivo)

    def recibir(self, daño):
        if self.defendiendo:
            daño /= 2
        antes = self.vida
        self.vida -= daño
        return antes - self.vida

    @abstractmethod
    def habilidad(self, combate, objetivo):
        """Cada personaje tiene la suya; devuelve la lista de golpes que da."""


class Guerrera(Personaje):
    HABILIDAD = "Guardia"
    APUNTA = False  # atributos de clase: valen para todas las Guerreras

    def __init__(self):
        super().__init__("Guerrera", 100, 28, 22)

    def daño_contra(self, objetivo):
        return super().daño_contra(objetivo) * 1.2

    def habilidad(self, combate, objetivo):
        combate.activo.guardia = self  # hasta el siguiente turno de su bando
        return []


class Mago(Personaje):
    HABILIDAD = "Tormenta"
    APUNTA = False

    def __init__(self):
        super().__init__("Mago", 70, 22, 8)

    def daño_contra(self, objetivo):
        return self.ataque

    def habilidad(self, combate, objetivo):
        return [self.golpear(enemigo, self.ataque / 2) for enemigo in combate.rival.vivos()]


class Arquera(Personaje):
    HABILIDAD = "Flecha certera"
    APUNTA = True

    def __init__(self):
        super().__init__("Arquera", 80, 20, 12)

    def daño_contra(self, objetivo):
        daño = super().daño_contra(objetivo)
        return daño * 2 if self.ataque > objetivo.defensa else daño

    def habilidad(self, combate, objetivo):
        golpe = self.atacar(objetivo)
        objetivo.defensa -= 10
        return [golpe]


@dataclass
class Accion:
    """La decisión de un turno: quién, qué («atacar», «habilidad» o «defender») y a quién."""

    personaje: Personaje
    tipo: str
    objetivo: Personaje | None = None


class Equipo:
    def __init__(self, nombre, personajes):
        self.nombre = nombre
        self.personajes = personajes  # composición: el equipo tiene sus personajes
        self.ultimo = None
        self.guardia = None

    def vivos(self):
        return [p for p in self.personajes if p.vivo]

    @property
    def derrotado(self):
        return not self.vivos()


class Combate:
    def __init__(self, izquierda, derecha):
        self.equipos = [izquierda, derecha]
        self.turno = 1
        self._activo = 0

    @property
    def activo(self):
        return self.equipos[self._activo]

    @property
    def rival(self):
        return self.equipos[1 - self._activo]

    @property
    def ganador(self):
        for equipo, otro in (self.equipos, self.equipos[::-1]):
            if otro.derrotado:
                return equipo
        return None

    def objetivos(self):
        """Los enemigos que se pueden elegir; con la Guardia, solo ella."""
        guardia = self.rival.guardia
        return [guardia] if guardia and guardia.vivo else self.rival.vivos()

    def pueden_actuar(self):
        """Todos los vivos menos el que actuó el turno anterior (salvo que quede solo)."""
        vivos = self.activo.vivos()
        return vivos if len(vivos) == 1 else [p for p in vivos if p is not self.activo.ultimo]

    def acciones_validas(self):
        if self.ganador:
            return []
        acciones = []
        for p in self.pueden_actuar():
            if p.recarga == 0:
                objetivos = self.objetivos() if p.APUNTA else [None]
                acciones += [Accion(p, "habilidad", o) for o in objetivos]
            acciones += [Accion(p, "atacar", o) for o in self.objetivos()]
            acciones.append(Accion(p, "defender"))
        return acciones

    def aplicar(self, accion):
        if accion not in self.acciones_validas():
            raise ValueError(f"acción no válida en este turno: {accion}")
        for p in self.activo.personajes:
            p.recarga = max(0, p.recarga - 1)
        p = accion.personaje
        if accion.tipo == "atacar":
            golpes = [p.atacar(accion.objetivo)]
        elif accion.tipo == "habilidad":
            golpes = p.habilidad(self, accion.objetivo)  # polimorfismo otra vez
            p.recarga = 2
        else:
            p.defendiendo = True
            golpes = []
        self.activo.ultimo = p
        if not self.ganador:
            self._pasar_turno()
        return golpes

    def _pasar_turno(self):
        self._activo = 1 - self._activo
        self.turno += 1
        self.activo.guardia = None  # la Guardia y la defensa duran hasta aquí
        for p in self.activo.personajes:
            p.defendiendo = False  # la defensa dura hasta que vuelve a jugar su bando


# --- Lo que se ve y las teclas: lo único que usa PyPex ------------------------------------

SITIOS = [(206, 244), (132, 204), (66, 250)]


def load():
    global imagenes, cuadros
    px.window.set_scale(2)
    imagenes = {(n, b): px.graphics.new_sprite(f"assets/{n.lower()}_{b}.png")
                for n in ("Guerrera", "Mago", "Arquera") for b in ("luz", "sombra")}
    cuadros = [px.graphics.new_quad(32 * i, 0, 32, 32) for i in range(4)]
    empezar()


def empezar():
    global combate, elegido, apuntado, mensaje
    combate = Combate(Equipo("Luz", [Guerrera(), Mago(), Arquera()]),
                      Equipo("Sombra", [Guerrera(), Mago(), Arquera()]))
    elegido, apuntado = combate.pueden_actuar()[0], 0
    mensaje = "1, 2, 3: guardián · ← →: objetivo · A: atacar · H: habilidad · D: defender"


def contar(accion, golpes):
    p = accion.personaje
    if accion.tipo == "defender":
        return f"{p.nombre} se defiende."
    if accion.tipo == "habilidad":
        return f"{p.nombre} usa {p.HABILIDAD}: " + (", ".join(f"−{g.daño}" for g in golpes) or "solo la pueden atacar a ella.")
    g = golpes[0]
    return f"{g.atacante.nombre} ataca a {g.objetivo.nombre}: −{g.daño}" + (". ¡Derribado!" if g.derribado else "")


def keypressed(key):
    global elegido, apuntado, mensaje
    if key == "r":
        empezar()
        return
    if combate.ganador:
        return
    enemigos = combate.objetivos()
    if key in ("1", "2", "3"):
        p = combate.activo.personajes[int(key) - 1]
        if p in combate.pueden_actuar():
            elegido = p
        else:
            mensaje = f"{p.nombre} no puede actuar este turno."
    elif key in ("left", "right"):
        apuntado = (apuntado + (1 if key == "right" else -1)) % len(enemigos)
    elif key in ("a", "h", "d"):
        objetivo = enemigos[apuntado % len(enemigos)]
        if key == "a":
            accion = Accion(elegido, "atacar", objetivo)
        elif key == "h":
            accion = Accion(elegido, "habilidad", objetivo if elegido.APUNTA else None)
        else:
            accion = Accion(elegido, "defender")
        if accion not in combate.acciones_validas():
            mensaje = f"{elegido.HABILIDAD}: faltan {elegido.recarga} turnos."
            return
        mensaje = contar(accion, combate.aplicar(accion))
        if combate.ganador:
            mensaje += f" ¡Gana {combate.ganador.nombre}! R: otra vez"
        else:
            elegido, apuntado = combate.pueden_actuar()[0], 0


def dibujar(p, lado, i):
    x, y = SITIOS[i]
    x = x if lado == 0 else 640 - x
    imagen = imagenes[p.nombre, ("luz", "sombra")[lado]]
    px.graphics.draw(imagen, x, y, quad=cuadros[0 if p.vivo else 3], flip_x=lado == 1, scale_x=2,
                     origin_x=16, origin_y=32)
    px.graphics.set_color(1, 1, 1)
    nombre = f"{i + 1}. {p.nombre}" if lado == combate.equipos.index(combate.activo) else p.nombre
    estado = (" (def.)" if p.defendiendo else "") + (f" ({p.recarga})" if p.recarga else "")
    px.graphics.printf(f"{nombre} {p.vida}{estado}", x - 60, y - 92, 120, "center")
    px.graphics.set_color(0.2, 0.2, 0.25)
    px.graphics.rectangle("fill", x - 25, y - 78, 50, 5)
    px.graphics.set_color(0.35, 0.85, 0.4)
    px.graphics.rectangle("fill", x - 25, y - 78, 50 * p.vida / p.vida_max, 5)


def marca(p, rgb):
    lado = 0 if p in combate.equipos[0].personajes else 1
    x, y = SITIOS[combate.equipos[lado].personajes.index(p)]
    x = x if lado == 0 else 640 - x
    px.graphics.set_color(*rgb)
    px.graphics.polygon("fill", [x - 5, y - 106, x + 5, y - 106, x, y - 100])


def draw():
    px.graphics.set_background_color(0.16, 0.13, 0.22)
    for lado, equipo in enumerate(combate.equipos):
        for i, p in enumerate(equipo.personajes):
            dibujar(p, lado, i)
    if not combate.ganador:
        marca(elegido, (1, 0.85, 0.4))
        enemigos = combate.objetivos()
        marca(enemigos[apuntado % len(enemigos)], (1, 0.4, 0.35))
    px.graphics.set_color(1, 1, 1)
    px.graphics.printf(f"Turno {combate.turno} · juega {combate.activo.nombre}", 0, 20, 640, "center")
    px.graphics.printf(mensaje, 0, 300, 640, "center")


px.run("Guardianes, paso 5", 640, 360)
