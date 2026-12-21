# Sugerencias de mejora · POO en PyPex

**Estado:** documento de propuestas, no de decisiones. No modifica el
[contrato](contrato-api.md) ni D-022. Fecha: 20 de diciembre de 2026.

**Actualización del 21 de diciembre de 2026:** H2, H3 y H4 están corregidos en
el motor, sin publicar. De H4 se corrigió el mensaje; `doctor` no analiza los
métodos de las clases.

## 1. Punto de partida

Los juegos de PyPex son programas de Python normales: la programación
orientada a objetos (POO) del lenguaje ya funciona en ellos. El motor no
impone clases base ni una jerarquía de entidades o escenas (D-022); su
modelo de ciclo de vida son funciones con nombres fijos.

Además, la API pública ya tiene objetos con métodos y atributos (`Rect`,
`Sprite`, `Font`, `Source`, `TileMap`, sistemas de partículas, `World` y
demás objetos de `px.physics`). Los juegos pueden usar sus propias clases y
combinarlas con esos objetos.

## 2. Qué se puede usar hoy

Todo lo habitual de un curso de POO en Python funciona dentro de `load`,
`update(dt)` y `draw`, o en las funciones de una escena:

- Clases, objetos, `__init__`, `self`, atributos de instancia y de clase.
- Métodos, `@property`, getters y setters, encapsulación con `_` y `__`.
- `@classmethod`, `@staticmethod`.
- Herencia simple y múltiple, `super()`, sobrescritura, polimorfismo y
  composición.
- Clases abstractas con `abc`, `Protocol`, `dataclasses` y anotaciones de
  tipo.
- Métodos especiales como `__str__`, `__repr__`, `__eq__`, `__len__`,
  `__iter__`, `__getitem__` y `__call__`.
- Excepciones propias: se propagan como cualquier error de Python.
- `__slots__`, mixins, genéricos y metaclasses si el curso los incluye.

El motor ya acepta una instancia como juego o como escena:

```python
import pypex as px


class Partida:
    def __init__(self):
        self.puntos = 0

    def update(self, dt):
        self.puntos += 1


px.run("POO", 640, 480, game=Partida())
```

```python
class Partida:
    def enter(self, nivel):
        self.nivel = nivel

    def update(self, dt):
        pass

    def draw(self):
        pass


px.scene.switch(Partida(), nivel=1)
```

A `px.scene.switch` y `px.scene.push` se les pasa una instancia, no la clase.
Los objetos del motor se usan preferentemente por composición: los
constructores de las clases exportadas no forman parte de la API pública
(D-049), así que conviene no heredar de ellos.

## 3. Hallazgos

- **H1 · Falta de material docente.** No hay guía ni ejemplo ejecutable de
  POO en PyPex. Los tutoriales evitan clases a propósito y el único juego de
  referencia que usa una clase es `Bike` en `games/motocross/moto.py`.
- **H2 · Recursos con `game=instancia`.** `pypex.core._root_of()` busca
  `__file__` en el objeto indicado en `px.run(game=...)`. Una instancia de
  una clase propia no tiene ese atributo, así que las rutas relativas de
  imágenes, sonidos y mapas se resuelven desde el directorio actual en vez
  de la carpeta del juego. Se puede evitar pasando `root=`, pero es una
  trampa fácil de encontrar al empezar con clases.
- **H3 · Escenas recordadas por `id()`.** `pypex.scene` guarda en `_loaded`
  los `id()` de las escenas ya cargadas para llamar a `load()` una sola vez
  por `run`. Si una instancia se descarta y Python reutiliza su `id` para
  una instancia nueva, la nueva podría saltarse `load()`.
- **H4 · `pypex doctor` con `main.py` basado en clases.** La revisión del
  proyecto solo mira funciones de nivel superior en `main.py`. No comprueba
  las firmas de métodos de clase y puede mostrar «Funciones de PyPex:
  ninguna (el juego no hará nada)» aunque el juego funcione.
- **H5 · Herencia sobre clases del motor.** `Sprite`, `Font`, `Quad`,
  `Source`, `TileMap` y `Hit` se crean con funciones (`new_sprite`,
  `new_font`, etc.); sus constructores no son API pública (D-049). La guía
  debe enseñar composición y herencia entre clases propias, no sobre estas.

## 4. Propuestas priorizadas

1. **Guía y ejemplo de POO.** Un documento en español con un juego pequeño
   jugable que recorra el temario habitual (clases, encapsulación,
   propiedades, herencia, polimorfismo, composición, clases abstractas,
   métodos especiales, `dataclasses` y excepciones propias), más un ejemplo
   en `examples/` y una prueba sin pantalla que lo arranque.
2. **Corregir la raíz de recursos en `px.run(game=instancia)`.** Si la
   instancia no tiene `__file__`, usar el archivo del módulo donde se define
   su clase; si no se encuentra, mantener el respaldo actual. Añadir prueba
   con un módulo temporal y un recurso relativo.
3. **Guardar escenas por identidad en `px.scene`.** Conservar referencias a
   las escenas cargadas (o comparar por identidad) en lugar de usar solo
   `id()`. Añadir prueba con dos instancias distintas de la misma clase.
4. **Ampliar `pypex doctor`.** Reconocer métodos de clases definidas en
   `main.py`, descontar `self` al comprobar sus parámetros y evitar el
   mensaje engañoso cuando el juego se pasa con `game=`.
5. **Opcional · Lección de POO en el curso.** Añadir a `course_videogame`
   una lección que reescriba una parte de Pong con clases, si el curso lo
   necesita.

## 5. Descartado por ahora

- Añadir `px.Entity`, `px.Scene` o una API de clases obligatoria en el
  motor. No hace falta para usar POO y contradice D-022, que retiró la
  jerarquía de clases tras comprobar que complicaba el juego mínimo.
- Prometer que las subclases de objetos del motor son API estable mientras
  sus constructores no lo sean (D-049).

## 6. Pendiente de decidir

- Si la guía va en `docs/` (por ejemplo, `docs/tutorial/poo.md`) o como
  lección del curso en `course_videogame`.
- Qué propuestas se implementan y en qué versión.
- Si se quiere un ejemplo solo con formas dibujadas o con imágenes propias.
- Si se amplía `pypex doctor` en la misma tarea o en otra separada.
