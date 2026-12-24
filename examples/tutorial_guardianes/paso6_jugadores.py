"""Tutorial de Guardianes, paso 6: una persona y la máquina con la misma interfaz.

Jugador es la clase base; Humano elige con el menú y Maquina decide sola.
Flechas: elegir · Enter: aceptar · Retroceso: volver · R: contra la máquina · T: dos jugadores.
"""

import copy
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

    def prever(self, accion):
        """Los golpes que daría ``accion``, probada en una copia: este combate no cambia."""
        copia, accion_copia = copy.deepcopy((self, accion))  # juntas, para que la acción apunte a la copia
        return copia.aplicar(accion_copia)

    def _pasar_turno(self):
        self._activo = 1 - self._activo
        self.turno += 1
        self.activo.guardia = None  # la Guardia y la defensa duran hasta aquí
        for p in self.activo.personajes:
            p.defendiendo = False  # la defensa dura hasta que vuelve a jugar su bando


# --- Quién decide: Jugador, Humano y Maquina -----------------------------------------

ACEPTAR = {"return", "space", "kp_enter"}
VOLVER = {"backspace", "escape"}
ANTES = {"up", "left", "w", "a"}
DESPUES = {"down", "right", "s", "d"}
TIPOS = ["atacar", "habilidad", "defender"]


class Jugador:
    """Lo común: el equipo que lleva y la acción que entrega (None mientras decide)."""

    def __init__(self, equipo):
        self.equipo = equipo
        self.accion = None

    def empezar_turno(self, combate):
        self.accion = None

    def actualizar(self, dt):
        pass

    def tecla(self, nombre):
        """Devuelve True si usó la tecla."""
        return False


class Humano(Jugador):
    """Elige en tres pasos: personaje, acción y, si hace falta, objetivo."""

    def empezar_turno(self, combate):
        super().empezar_turno(combate)
        self.combate = combate
        self.paso = "personaje"
        self.elegido = None
        self.tipo = None
        self.indice = 0

    def opciones(self):
        """Lo que se puede elegir en el paso actual, para moverse y para dibujarlo."""
        validas = self.combate.acciones_validas()
        if self.paso == "personaje":
            return list(dict.fromkeys(a.personaje for a in validas))
        if self.paso == "accion":
            return [t for t in TIPOS if any(a.personaje is self.elegido and a.tipo == t for a in validas)]
        return self._objetivos(self.tipo)

    def _objetivos(self, tipo):
        return [a.objetivo for a in self.combate.acciones_validas() if a.personaje is self.elegido and a.tipo == tipo]

    def tecla(self, nombre):
        if self.accion:
            return False
        opciones = self.opciones()
        if nombre in ANTES or nombre in DESPUES:
            self.indice = (self.indice + (1 if nombre in DESPUES else -1)) % len(opciones)
        elif nombre in ACEPTAR:
            self._aceptar(opciones[self.indice])
        elif nombre in VOLVER:
            return self._volver()
        else:
            return False
        return True

    def _aceptar(self, opcion):
        if self.paso == "personaje":
            self.elegido, self.paso = opcion, "accion"
        elif self.paso == "accion":
            self.tipo = opcion
            if self._objetivos(opcion) == [None]:  # Defender, Guardia y Tormenta no apuntan
                self.accion = Accion(self.elegido, opcion)
            else:
                self.paso = "objetivo"
        else:
            self.accion = Accion(self.elegido, self.tipo, opcion)
        self.indice = 0

    def _volver(self):
        if self.paso == "personaje":
            return False  # nada que deshacer: la escena abre la pausa
        self.paso = "personaje" if self.paso == "accion" else "accion"
        self.indice = 0
        return True


class Maquina(Jugador):
    """Prueba cada acción en una copia del combate y elige la de más puntos."""

    ESPERA = 0.6

    def empezar_turno(self, combate):
        super().empezar_turno(combate)
        self._elegida = max(combate.acciones_validas(), key=lambda a: puntuar(combate, a))  # empate: la primera
        self.espera = self.ESPERA

    def actualizar(self, dt):
        self.espera -= dt
        if self.espera <= 0 and self.accion is None:
            self.accion = self._elegida


def puntuar(combate, accion):
    golpes = combate.prever(accion)
    puntos = sum(g.daño + 40 * g.derribado for g in golpes)
    p = accion.personaje
    if accion.tipo == "habilidad" and p.HABILIDAD == "Guardia":
        puntos += 25 * any(a is not p and a.vida < 0.35 * a.vida_max for a in combate.activo.vivos())
    if accion.tipo == "defender":
        puntos += 20 * (p.vida < 0.3 * p.vida_max)
    return puntos

# --- Lo que se ve y las teclas: lo único que usa PyPex ------------------------------------

SITIOS = [(206, 244), (132, 204), (66, 250)]
NOMBRE = {"atacar": "Atacar", "defender": "Defender"}


def load():
    global imagenes, cuadros
    px.window.set_scale(2)
    imagenes = {(n, b): px.graphics.new_sprite(f"assets/{n.lower()}_{b}.png")
                for n in ("Guerrera", "Mago", "Arquera") for b in ("luz", "sombra")}
    cuadros = [px.graphics.new_quad(32 * i, 0, 32, 32) for i in range(4)]
    empezar(contra_maquina=True)


def empezar(contra_maquina):
    global combate, jugadores, mensaje
    luz = Equipo("Luz", [Guerrera(), Mago(), Arquera()])
    sombra = Equipo("Sombra", [Guerrera(), Mago(), Arquera()])
    combate = Combate(luz, sombra)
    jugadores = [Humano(luz), Maquina(sombra) if contra_maquina else Humano(sombra)]  # 1 o 2 jugadores
    mensaje = "R: contra la máquina · T: dos jugadores"
    jugador().empezar_turno(combate)


def jugador():
    return jugadores[combate.equipos.index(combate.activo)]


def update(dt):
    global mensaje
    if combate.ganador:
        return
    j = jugador()
    j.actualizar(dt)  # a la persona no le hace nada; a la máquina le cuenta la espera
    if j.accion:
        golpes = combate.aplicar(j.accion)
        p = j.accion.personaje
        daños = ", ".join(f"−{g.daño}" for g in golpes)
        mensaje = f"{p.nombre} de {j.equipo.nombre}: " + (
            NOMBRE.get(j.accion.tipo, p.HABILIDAD) + (f" {daños}" if daños else ""))
        if combate.ganador:
            mensaje += f". ¡Gana {combate.ganador.nombre}! R o T: otra vez"
        else:
            jugador().empezar_turno(combate)


def keypressed(key):
    if key in ("r", "t"):
        empezar(contra_maquina=key == "r")
    elif not combate.ganador:
        jugador().tecla(key)  # la escena no pregunta quién juega: llama al mismo método


def dibujar(p, lado, i):
    x, y = SITIOS[i]
    x = x if lado == 0 else 640 - x
    imagen = imagenes[p.nombre, ("luz", "sombra")[lado]]
    px.graphics.draw(imagen, x, y, quad=cuadros[0 if p.vivo else 3], flip_x=lado == 1, scale_x=2,
                     origin_x=16, origin_y=32)
    px.graphics.set_color(1, 1, 1)
    estado = (" (def.)" if p.defendiendo else "") + (f" ({p.recarga})" if p.recarga else "")
    px.graphics.printf(f"{p.nombre} {p.vida}{estado}", x - 60, y - 92, 120, "center")
    px.graphics.set_color(0.2, 0.2, 0.25)
    px.graphics.rectangle("fill", x - 25, y - 78, 50, 5)
    px.graphics.set_color(0.35, 0.85, 0.4)
    px.graphics.rectangle("fill", x - 25, y - 78, 50 * p.vida / p.vida_max, 5)


def draw():
    px.graphics.set_background_color(0.16, 0.13, 0.22)
    for lado, equipo in enumerate(combate.equipos):
        for i, p in enumerate(equipo.personajes):
            dibujar(p, lado, i)
    px.graphics.set_color(1, 1, 1)
    px.graphics.printf(f"Turno {combate.turno} · juega {combate.activo.nombre}", 0, 12, 640, "center")
    px.graphics.printf(mensaje, 0, 270, 640, "center")
    j = jugador()
    if combate.ganador:
        return
    if isinstance(j, Maquina):
        px.graphics.printf("La máquina piensa...", 0, 300, 640, "center")
        return
    titulo = {"personaje": "¿Quién actúa?", "accion": "¿Qué hace?", "objetivo": "¿A quién?"}[j.paso]
    px.graphics.printf(titulo, 40, 290, 200)
    for i, o in enumerate(j.opciones()):  # el menú del Humano, tal cual
        texto = f"{o.nombre} {o.vida}" if isinstance(o, Personaje) else NOMBRE.get(o) or j.elegido.HABILIDAD
        px.graphics.set_color(*((1, 0.85, 0.4) if i == j.indice else (0.8, 0.8, 0.85)))
        px.graphics.print(("> " if i == j.indice else "  ") + texto, 220 + 140 * i, 290)


px.run("Guardianes, paso 6", 640, 360)
