"""Los guardianes: una clase base abstracta y tres subclases (DISENO.md §4).

No importa pypex: se puede leer y probar sin abrir ninguna ventana.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class Golpe:
    """Lo que pasó en un golpe, para contarlo en pantalla."""

    atacante: "Personaje"
    objetivo: "Personaje"
    daño: int
    derribado: bool


class Personaje(ABC):
    """Lo común a todos: vida, ataque, defensa y cómo se da y se recibe daño."""

    def __init__(self, nombre, vida, ataque, defensa):
        self.nombre = nombre
        self.vida_max = min(vida, 100)
        self.ataque = ataque
        self._vida = self.vida_max
        self._defensa = defensa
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
        self._defensa = max(0, valor)

    @property
    def vivo(self):
        return self._vida > 0

    def daño_contra(self, objetivo):
        """La regla general; cada subclase la cambia a su manera."""
        return max(5, self.ataque - objetivo.defensa)

    def atacar(self, objetivo):
        return self.golpear(objetivo, self.daño_contra(objetivo))  # polimorfismo

    def golpear(self, objetivo, daño):
        hecho = objetivo.recibir(daño)
        return Golpe(self, objetivo, hecho, not objetivo.vivo)

    def recibir(self, daño):
        if self.defendiendo:
            daño /= 2
        antes = self.vida
        self.vida -= daño  # pasa por el setter: nunca baja de 0
        return antes - self.vida

    @abstractmethod
    def habilidad(self, combate, objetivo):
        """Cada personaje tiene la suya; devuelve la lista de golpes que da."""

    def __repr__(self):
        return f"{self.nombre}({self.vida}/{self.vida_max})"


class Guerrera(Personaje):
    HABILIDAD = "Guardia"
    APUNTA = False  # la habilidad no necesita objetivo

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
        return self.ataque  # ignora la defensa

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
        objetivo.defensa -= 10  # hasta el final del combate
        return [golpe]
