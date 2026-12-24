"""Quién decide cada turno: una persona con el menú o la máquina (DISENO.md §2.6 y §4).

La escena llama a los mismos métodos sin saber quién juega.
"""

from combate import Accion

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
