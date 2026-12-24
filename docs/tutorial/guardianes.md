# Tutorial: Guardianes, programación orientada a objetos

En este tutorial construirás **Guardianes del Reino Antiguo**, un combate por
turnos entre dos bandos de tres guardianes, y por el camino aprenderás
programación orientada a objetos (POO): clases, objetos, propiedades, herencia,
polimorfismo, composición y clases abstractas. Cada paso es un programa
completo que puedes ejecutar, y al terminar tendrás lo esencial de
[`games/guardianes/`](../../games/guardianes/).

PyPex no te obliga a usar clases: sus juegos son funciones `load`, `update(dt)`
y `draw`. Aquí las clases son una decisión del juego, y conviven con esas
funciones sin problema. Conviene haber hecho antes el
[tutorial de Invasores](README.md) o el [de escenas](escenas.md).

| Paso | Idea nueva de POO | En el juego |
| --- | --- | --- |
| 1 | Clase, objeto, `__init__` y `self` | Un `Personaje` y dos objetos que se atacan |
| 2 | Encapsulamiento y `@property` | La vida nunca baja de 0 |
| 3 | Herencia, `super()` y polimorfismo | Guerrera, Mago y Arquera atacan distinto |
| 4 | Composición y `@dataclass` | `Equipo` y `Combate`: las reglas del turno |
| 5 | Clase abstracta y atributos de clase | Las habilidades |
| 6 | La misma interfaz en dos clases | Una persona o la máquina |
| 7 | Objetos que PyPex llama | Las pantallas del juego final |
| 8 | — | Repartir el juego |

Los programas de los pasos 1 a 6 están en
[`examples/tutorial_guardianes/`](../../examples/tutorial_guardianes/); el paso 7
recorre el juego final. El [documento de diseño](../../games/guardianes/DISENO.md)
tiene el diagrama de clases completo.

## Antes de empezar

**Necesitas PyPex 0.10 o posterior** y Python 3.10 o posterior.

```bash
pip install --upgrade "pypex-engine>=0.10"
```

Crea una carpeta para tu juego y copia dentro la carpeta `assets/` de
`examples/tutorial_guardianes/`: son los seis guardianes, cada uno en una tira de
cuatro fotogramas (quieto, ataque, golpeado y derribado). Los pasos del
repositorio también se pueden ejecutar directamente:

```bash
python examples/tutorial_guardianes/paso1_clases.py
```

## Paso 1 · Una clase y dos objetos

Una **clase** es un molde: dice qué datos tiene algo y qué sabe hacer. Todos los
personajes tienen nombre, vida, ataque y defensa, y todos saben atacar:

```python
class Personaje:
    """El molde: todos los personajes tienen nombre, vida, ataque y defensa."""

    def __init__(self, nombre, vida, ataque, defensa):
        self.nombre = nombre
        self.vida = vida
        self.ataque = ataque
        self.defensa = defensa
```

`__init__` se ejecuta al crear cada **objeto**, y `self` es ese objeto: la vida
de la Guerrera es `guerrera.vida` y la del Mago, `mago.vida`. Con un molde salen
tantos como quieras:

```python
    guerrera = Personaje("Guerrera", 100, 28, 22)  # dos objetos de la misma clase
    mago = Personaje("Mago", 70, 22, 8)
```

Un **método** es una función de la clase. `atacar` recibe al objetivo, le quita
vida y devuelve el daño, que es el ataque menos la defensa, como mínimo 5:

```python
    def atacar(self, objetivo):
        daño = max(5, self.ataque - objetivo.defensa)
        objetivo.vida -= daño
        return daño
```

Fíjate en que `Personaje` no sabe nada de PyPex: no dibuja ni lee teclas. Eso lo
hacen las funciones de siempre, `keypressed` y `draw`:

```python
    if key == "space":
        mensaje = f"La Guerrera ataca al Mago: −{guerrera.atacar(mago)}"
```

Ejecuta el paso y pulsa `Espacio` hasta el final. ¿Ves el problema? El Mago
llega a **−10** de vida y sigue atacando. Nadie impide que la vida baje de 0.

## Paso 2 · Encapsulamiento y propiedades

La vida no debería cambiarse a lo loco: debería pasar siempre por una regla que
la mantenga entre 0 y el máximo. Eso es el **encapsulamiento**. En Python se
marca con un `_` delante (por convención: «esto no se toca desde fuera») y se
expone con una **propiedad**:

```python
        self._vida = self.vida_max  # con _: solo se cambia a través de la propiedad

    @property
    def vida(self):
        return self._vida

    @vida.setter
    def vida(self, valor):
        self._vida = max(0, min(self.vida_max, round(valor)))
```

`@property` es un **decorador**: hace que `p.vida` se lea como un atributo pero
ejecute el método. `@vida.setter` hace lo mismo al escribir. Así, la línea de
`atacar` no cambia y, aun así, la vida ya no baja de 0:

```python
        objetivo.vida -= max(5, self.ataque - objetivo.defensa)  # pasa por el setter
```

Son los «getters y setters» de otros lenguajes, pero sin escribir
`get_vida()` en todas partes. Una propiedad sin setter es de **solo lectura**,
ideal para datos que se calculan:

```python
    @property
    def vivo(self):  # solo de lectura: se calcula a partir de la vida
        return self._vida > 0
```

Al dibujar, quien no está vivo usa el cuarto fotograma de su tira, el derribado:

```python
    cuadro = cuadros[0 if p.vivo else 3]
```

Solo llevan propiedad los datos que se validan o se calculan. `nombre`,
`vida_max` y `ataque` no cambian, así que son atributos normales: escribir una
propiedad para cada uno sería relleno.

## Paso 3 · Herencia y polimorfismo

Cada guardián ataca distinto: la Guerrera hace un 20 % más, el Mago ignora la
defensa y la Arquera dobla el daño si su ataque supera la defensa del objetivo.
Con una sola clase acabaríamos llenando `atacar` de `if`. Mejor, una **subclase**
por guardián que **hereda** todo lo de `Personaje` y cambia solo lo distinto.

Primero, separamos en `Personaje` la parte que cambia, el cálculo del daño:

```python
    def daño_contra(self, objetivo):
        """La regla general; cada subclase la cambia a su manera."""
        return max(5, self.ataque - objetivo.defensa)

    def atacar(self, objetivo):
        antes = objetivo.vida
        objetivo.vida -= self.daño_contra(objetivo)  # polimorfismo: ¿qué daño_contra? el de su clase
        return antes - objetivo.vida
```

Las subclases se escriben con la clase base entre paréntesis. `super()` llama a
la versión de la clase base: en el constructor, para guardar las cifras, y en
`daño_contra`, para ampliar la regla general en vez de copiarla:

```python
class Guerrera(Personaje):
    def __init__(self):
        super().__init__("Guerrera", 100, 28, 22)

    def daño_contra(self, objetivo):
        return super().daño_contra(objetivo) * 1.2  # la regla general, un 20 % más
```

El Mago **sobrescribe** el método entero, sin `super()`:

```python
    def daño_contra(self, objetivo):
        return self.ataque  # ignora la defensa
```

Y aquí está el **polimorfismo**: el código que ataca es el mismo para los tres,
sin preguntar de qué clase es cada uno. Cada objeto responde con su propio
`daño_contra`:

```python
        daño = atacante.atacar(objetivo)  # la misma línea para las tres clases
```

Ejecuta el paso y pulsa `Espacio`: cada uno ataca al primer enemigo en pie, la
Guerrera rival. La Guerrera le hace 7, el Mago 22 (ignora su armadura) y la
Arquera solo 5. El mensaje dice la clase de cada atacante: el mismo método,
tres resultados. Si mañana añades una Curandera, esa línea no cambia.

## Paso 4 · Composición: equipos y combate

La herencia dice «un Mago **es un** Personaje». La **composición** dice «un
combate **tiene** dos equipos y un equipo **tiene** tres personajes». Es la otra
forma de relacionar clases, y la más frecuente:

```python
class Equipo:
    def __init__(self, nombre, personajes):
        self.nombre = nombre
        self.personajes = personajes  # composición: el equipo tiene sus personajes
        self.ultimo = None
```

`Combate` guarda las reglas del turno: quién juega, quién puede actuar (no el
mismo del turno anterior), qué acciones valen y quién gana. **No dibuja ni lee
teclas**, así que se puede probar sin abrir una ventana:

```python
    def pueden_actuar(self):
        """Todos los vivos menos el que actuó el turno anterior (salvo que quede solo)."""
        vivos = self.activo.vivos()
        return vivos if len(vivos) == 1 else [p for p in vivos if p is not self.activo.ultimo]
```

Una decisión de turno son tres datos: quién, qué y a quién. Para clases que solo
guardan datos, el decorador `@dataclass` escribe solo `__init__`, la
comparación con `==` y un texto legible:

```python
@dataclass
class Accion:
    """La decisión de un turno: quién, qué («atacar» o «defender») y a quién."""

    personaje: Personaje
    tipo: str
    objetivo: Personaje | None = None
```

Gracias a la comparación automática, `Combate` comprueba una acción con una
sola línea antes de aplicarla:

```python
        if accion not in self.acciones_validas():
            raise ValueError(f"acción no válida en este turno: {accion}")
```

Defenderse es otra acción: `recibir` parte el daño a la mitad, y `_pasar_turno`
quita la defensa cuando vuelve a jugar su bando. Ejecuta el paso: elige con `1`,
`2` y `3`, apunta con las flechas y ataca con `A` o defiéndete con `D`.

## Paso 5 · Una clase abstracta y las habilidades

Cada guardián tiene una habilidad: la Guardia de la Guerrera, la Tormenta del
Mago y la Flecha certera de la Arquera. Todos deben tener una, y `Combate` la
llamará en cualquiera, pero **no existe una habilidad general** que sirva por
defecto. Es justo el caso de un **método abstracto**:

```python
class Personaje(ABC):
```

```python
    @abstractmethod
    def habilidad(self, combate, objetivo):
        """Cada personaje tiene la suya; devuelve la lista de golpes que da."""
```

Ahora `Personaje(...)` da `TypeError`: no se puede crear un personaje genérico.
Y si alguien escribe un cuarto guardián y olvida la habilidad, el error salta al
crearlo, no a mitad de combate. Fíjate en que `daño_contra` **no** es abstracto:
tiene una regla general que sirve. Abstracto solo lo que no tiene versión
general.

Cada subclase implementa la suya:

```python
    def habilidad(self, combate, objetivo):
        return [self.golpear(enemigo, self.ataque / 2) for enemigo in combate.rival.vivos()]
```

El menú necesita saber cómo se llama cada habilidad y si pide objetivo. Son
datos de la clase, no de cada objeto: **atributos de clase**:

```python
class Guerrera(Personaje):
    HABILIDAD = "Guardia"
    APUNTA = False  # atributos de clase: valen para todas las Guerreras
```

Y `Combate` usa la habilidad sin preguntar el tipo, como hacía con `atacar`:

```python
            golpes = p.habilidad(self, accion.objetivo)  # polimorfismo otra vez
            p.recarga = 2
```

La Flecha certera baja la defensa del objetivo, así que la defensa pasa a ser
también una propiedad que nunca baja de 0:

```python
        self._defensa = max(0, valor)  # la Flecha certera la baja, nunca por debajo de 0
```

Ejecuta el paso y prueba `H`. El número entre paréntesis junto a un guardián son
los turnos que faltan para repetir su habilidad.

## Paso 6 · Una persona o la máquina

Falta quién decide cada turno: una persona con el menú o la máquina. El combate
no debería preguntar cuál de las dos es. La solución son dos clases con **la
misma interfaz**: los mismos métodos con los mismos nombres. La clase base,
`Jugador`, guarda lo común y trae métodos que por defecto no hacen nada:

```python
class Jugador:
    """Lo común: el equipo que lleva y la acción que entrega (None mientras decide)."""

    def __init__(self, equipo):
        self.equipo = equipo
        self.accion = None

    def empezar_turno(self, combate):
        self.accion = None

    def actualizar(self, dt):
        pass
```

`Jugador` no es abstracta: «no hacer nada» es un comportamiento correcto por
defecto. A la máquina no le importan las teclas y a la persona no le hace falta
esperar. Cada subclase cambia solo lo que necesita: `Humano` cambia `tecla` (el
menú de tres pasos) y `Maquina` cambia `empezar_turno` y `actualizar`.

¿Cómo elige la máquina? Prueba cada acción posible en una **copia** del combate y
se queda con la que más puntos da. `copy.deepcopy` copia el combate entero, con
sus equipos y personajes:

```python
    def prever(self, accion):
        """Los golpes que daría ``accion``, probada en una copia: este combate no cambia."""
        copia, accion_copia = copy.deepcopy((self, accion))  # juntas, para que la acción apunte a la copia
        return copia.aplicar(accion_copia)
```

Los dos modos de juego son la misma partida con otros objetos:

```python
    jugadores = [Humano(luz), Maquina(sombra) if contra_maquina else Humano(sombra)]  # 1 o 2 jugadores
```

Y el bucle no distingue entre ellos:

```python
    j.actualizar(dt)  # a la persona no le hace nada; a la máquina le cuenta la espera
```

```python
        jugador().tecla(key)  # la escena no pregunta quién juega: llama al mismo método
```

Ejecuta el paso: `R` empieza contra la máquina y `T`, entre dos personas.

## Paso 7 · Del tutorial al juego

El juego final separa en archivos lo que el paso 6 tenía junto. Las reglas
(`personajes.py`, `combate.py` y `jugadores.py`) son las mismas clases, y **no
importan `pypex`**. Lo que usa el motor está en `escenas.py`:

- **Las pantallas son objetos.** `Portada`, `EscenaCombate`, `Pausa` y
  `Resultado` son clases normales con los métodos que PyPex llama (`enter`,
  `update`, `draw`, `keypressed`, `gamepadpressed`), y se pasan ya creadas a
  `px.scene`. No heredan de ninguna clase del motor:

  ```python
                px.scene.switch(EscenaCombate(), self.indice + 1)
  ```

  La pausa va **encima** del combate, que queda congelado debajo:

  ```python
            px.scene.push(Pausa())
  ```

- **El daño antes de confirmar.** La misma `prever` de la máquina enseña, sobre
  cada objetivo, cuánto daño le harías y si lo derribarías.
- **Las reglas no esperan a la animación.** `aplicar` cambia la vida al momento,
  pero la barra solo baja en el impacto: la escena guarda la vida que se ve
  aparte de la de verdad.

  ```python
        self.mostrada = {p: float(p.vida) for p in todos}  # la vida que se ve en la barra
  ```

- **Sensación de golpe:** destello, chispas, número de daño, temblor y una
  pausa de 0,05 s en cada golpe (0,12 s si derriba).
- **Arte y sonido propios,** generados por `assets/hacer_arte.py` y
  `sounds/hacer_sonidos.py`.

El [README del juego](../../games/guardianes/README.md) tiene los controles y
las reglas completas.

## Paso 8 · Repartir el juego

Como cualquier juego de PyPex:

```bash
pip install "pypex-engine[export]"
pypex export games/guardianes
```

Lee [Publica tu juego](../publica-tu-juego.md) para subirlo a itch.io.

## ¿Y ahora qué?

- Añade una cuarta guardiana, por ejemplo una Curandera que devuelve vida a su
  bando: una subclase con su `habilidad`, sin tocar `Combate`. Las pruebas de
  `tests/test_guardianes.py` lo hacen así.
- Haz una máquina más lista: otra subclase de `Jugador` que mire dos turnos
  adelante con `prever`.
- Deja elegir los tres guardianes de cada bando antes de combatir.
