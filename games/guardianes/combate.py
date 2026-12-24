"""Las reglas del turno (DISENO.md §2.3 y §4). No dibuja ni lee teclas."""

import copy
from dataclasses import dataclass

from personajes import Personaje

RECARGA = 2  # turnos del bando sin poder repetir la habilidad


@dataclass
class Accion:
    """La decisión de un turno: quién, qué («atacar», «habilidad» o «defender») y a quién."""

    personaje: Personaje
    tipo: str
    objetivo: Personaje | None = None


class Equipo:
    def __init__(self, nombre, personajes):
        self.nombre = nombre
        self.personajes = personajes
        self.ultimo = None   # quién actuó en el turno anterior del bando
        self.guardia = None  # la Guerrera que protege al bando, si la hay

    def vivos(self):
        return [p for p in self.personajes if p.vivo]

    @property
    def derrotado(self):
        return not self.vivos()


class Combate:
    def __init__(self, izquierda, derecha, empieza=0):
        self.equipos = [izquierda, derecha]
        self.turno = 1
        self._activo = empieza  # 0 la izquierda, 1 la derecha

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
            golpes = p.habilidad(self, accion.objetivo)
            p.recarga = RECARGA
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
            p.defendiendo = False
