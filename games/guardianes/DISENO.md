# Guardianes del Reino Antiguo · Documento de diseño

**Estado:** construido el 23/12/2026 (desde 0.15); el código sigue este documento. Las cifras son un
primer equilibrio que se ajustará jugando. Juego de ejemplo de PyPex (0BSD,
como todo `games/`); arte y sonidos propios, generados con Python (CC0).

## 1. La idea en una frase

Dos bandos de tres guardianes, una Guerrera, un Mago y una Arquera, se enfrentan
por turnos; gana quien deja al otro sin nadie en pie. Se juega contra la máquina
o entre dos personas en el mismo PC.

El juego existe sobre todo para **enseñar programación orientada a objetos
(POO)** con algo que apetezca jugar: cada regla del combate corresponde a una
clase, un método o una propiedad que se puede señalar en el código (sección 4).
Parte del ejercicio «Guardians of the Ancient Kingdom», sin seguirlo al pie de
la letra (sección 7).

## 2. Reglas del juego

### 2.1 Los personajes

| | Vida | Ataque | Defensa | Papel |
| --- | ---: | ---: | ---: | --- |
| **Guerrera** | 100 | 28 | 22 | Aguanta y castiga a los frágiles |
| **Mago** | 70 | 22 | 8 | Atraviesa cualquier armadura |
| **Arquera** | 80 | 20 | 12 | Rápida contra los que no se protegen bien |

La vida nunca baja de 0 ni pasa de su máximo, que nunca es mayor que 100.
Un personaje con vida 0 está derrotado: ya no actúa ni puede ser objetivo.

### 2.2 El daño

Daño base de un ataque: **ataque del atacante − defensa del objetivo, como
mínimo 5**. Cada personaje lo cambia a su manera (las reglas del enunciado):

| Personaje | Regla al atacar | Ejemplo |
| --- | --- | --- |
| Guerrera | Daño base **+20 %** | Contra el Mago: (28 − 8) × 1,2 = **24** |
| Mago | **Ignora la defensa**: el daño es su ataque | Contra la Guerrera: **22** |
| Arquera | Si su ataque **supera** la defensa del objetivo, **doble** daño | Contra el Mago: (20 − 8) × 2 = **24**; contra la Guerrera (20 < 22): **5** |

El daño se redondea al entero más cercano. Así sale un piedra, papel o tijera
suave: el Mago es la respuesta a la Guerrera, la Guerrera frena a la Arquera y
la Arquera castiga al Mago.

Golpes por turno de ataque, según la tabla:

| Atacante → objetivo | Guerrera | Mago | Arquera |
| --- | ---: | ---: | ---: |
| Guerrera | 7 | 24 | 19 |
| Mago | 22 | 22 | 22 |
| Arquera | 5 | 24 | 16 |

### 2.3 El turno

Los bandos se alternan; empieza Luz y, en la revancha, el bando que perdió,
porque quien empieza tiene ventaja. En su turno, cada bando hace **una acción
con uno de sus personajes vivos**:

1. Elige quién actúa. **No puede ser el mismo del turno anterior**, salvo que
   sea el único que queda en pie.
2. Elige qué hace:
   - **Atacar** a un enemigo.
   - **Habilidad** (tabla siguiente), si no está recargando.
   - **Defender:** hasta su siguiente turno recibe la **mitad** de daño.
3. Elige el objetivo, si la acción lo necesita.

| Personaje | Habilidad | Efecto | Recarga |
| --- | --- | --- | --- |
| Guerrera | **Guardia** | Hasta el siguiente turno de su bando, los ataques y habilidades enemigos que van a un solo objetivo solo pueden elegirla a ella. | 2 turnos |
| Mago | **Tormenta** | Daña a todos los enemigos vivos con la mitad de su ataque (11), ignorando la defensa. | 2 turnos |
| Arquera | **Flecha certera** | Ataca normalmente y además baja 10 la defensa del objetivo (como mínimo 0) hasta el final del combate. | 2 turnos |

«Recarga 2 turnos» significa que el personaje no puede volver a usar la
habilidad en los dos turnos siguientes de su bando. La recarga evita repetir
siempre la misma jugada; la regla de no repetir personaje obliga a usar a los
tres.

### 2.4 Fin del combate

Gana el bando que deja al otro sin personajes vivos. No hay empate: el bando que
ataca resuelve su acción entera antes de comprobar el final.

### 2.5 Modos

- **1 jugador:** tú llevas el bando de la izquierda y la máquina el de la
  derecha.
- **2 jugadores:** cada persona lleva un bando y se pasan el teclado (o usan un
  mando cada una). El combate muestra siempre de quién es el turno.

### 2.6 La máquina

Puntúa cada acción posible y elige la mejor:

- daño que haría (con la Tormenta, la suma a los tres);
- **+40** si derriba a alguien;
- Guardia: **+25** si un aliado tiene menos del 35 % de vida;
- Defender: **+20** si el personaje tiene menos del 30 % de vida.

Si hay empate, elige la primera en un orden fijo (por personaje: habilidad, atacar y defender), para que dos partidas con las
mismas jugadas salgan iguales. Espera unos 0,6 s antes de actuar, para que se
vea qué hace.

### 2.7 Controles

| Acción | Teclado | Mando |
| --- | --- | --- |
| Moverse por las opciones | flechas o `W` `A` `S` `D` | cruceta o palanca |
| Aceptar | `Enter` o `Espacio` | `A` |
| Volver atrás en el menú del turno | `Retroceso` o `Esc` | `B` |
| Pausa | `Esc` cuando no hay nada que deshacer en el menú | `Start` |

## 3. Pantallas

```mermaid
stateDiagram-v2
    [*] --> Portada
    Portada --> Combate: 1 jugador o 2 jugadores
    Combate --> Pausa: Esc / Start
    Pausa --> Combate: Seguir
    Pausa --> Portada: Salir del combate
    Combate --> Resultado: un bando sin personajes
    Resultado --> Combate: Revancha
    Resultado --> Portada: Volver
    Portada --> [*]: Esc
```

- **Portada:** título, «1 jugador», «2 jugadores» y los controles.
- **Combate:** los dos bandos frente a frente, barra de vida y recarga de cada
  personaje, un menú abajo con las opciones del turno y una línea que cuenta lo
  último que pasó, por ejemplo «La Arquera dispara: ¡doble daño! −24».
- **Pausa:** encima del combate (`px.scene.push`), que queda congelado.
- **Resultado:** qué bando ganó, cuántos turnos duró y quién hizo más daño.

## 4. Cómo usamos la POO

La regla: **cada clase, atributo y método está porque una regla del juego lo
necesita.** Abstracto solo lo que no tiene una versión general; nada de
interfaces vacías ni getters y setters de relleno. Si algo se puede quitar sin que el juego pierda una regla, no está.

### 4.1 El diagrama de clases

```mermaid
classDiagram
    direction TB

    class Personaje {
        <<abstracta>>
        +nombre: str
        +vida_max: int
        +ataque: int
        -_vida: int
        -_defensa: int
        +recarga: int
        +defendiendo: bool
        +vida: int «propiedad»
        +defensa: int «propiedad»
        +vivo: bool «propiedad»
        +daño_contra(objetivo) int
        +atacar(objetivo) Golpe
        +golpear(objetivo, daño) Golpe
        +recibir(daño) int
        +habilidad(combate, objetivo)* list~Golpe~
    }
    class Guerrera {
        +HABILIDAD: str$
        +APUNTA: bool$
        +daño_contra(objetivo) int
        +habilidad(combate, objetivo) list~Golpe~
    }
    class Mago {
        +HABILIDAD: str$
        +APUNTA: bool$
        +daño_contra(objetivo) int
        +habilidad(combate, objetivo) list~Golpe~
    }
    class Arquera {
        +HABILIDAD: str$
        +APUNTA: bool$
        +daño_contra(objetivo) int
        +habilidad(combate, objetivo) list~Golpe~
    }
    class Golpe {
        <<dataclass>>
        +atacante: Personaje
        +objetivo: Personaje
        +daño: int
        +derribado: bool
    }
    class Accion {
        <<dataclass>>
        +personaje: Personaje
        +tipo: str
        +objetivo: Personaje
    }
    class Equipo {
        +nombre: str
        +personajes: list~Personaje~
        +ultimo: Personaje
        +guardia: Personaje
        +vivos() list~Personaje~
        +derrotado: bool «propiedad»
    }
    class Combate {
        +equipos: list~Equipo~
        +turno: int
        +activo: Equipo «propiedad»
        +rival: Equipo «propiedad»
        +ganador: Equipo «propiedad»
        +objetivos() list~Personaje~
        +pueden_actuar() list~Personaje~
        +acciones_validas() list~Accion~
        +aplicar(accion) list~Golpe~
        +prever(accion) list~Golpe~
    }
    class Jugador {
        +equipo: Equipo
        +accion: Accion
        +empezar_turno(combate)
        +actualizar(dt)
        +tecla(nombre)
    }
    class Humano {
        +paso: str
        +elegido: Personaje
        +tipo: str
        +indice: int
        +empezar_turno(combate)
        +opciones() list
        +tecla(nombre) bool
    }
    class Maquina {
        +ESPERA: float$
        -espera: float
        +empezar_turno(combate)
        +actualizar(dt)
    }
    class Portada {
        +keypressed(key)
        +draw()
    }
    class EscenaCombate {
        -combate: Combate
        -jugadores: list~Jugador~
        +enter(modo)
        +update(dt)
        +keypressed(key)
        +draw()
    }
    class Pausa {
        +keypressed(key)
        +draw()
    }
    class Resultado {
        +enter(combate)
        +keypressed(key)
        +draw()
    }

    Personaje <|-- Guerrera
    Personaje <|-- Mago
    Personaje <|-- Arquera
    Jugador <|-- Humano
    Jugador <|-- Maquina
    Combate "1" *-- "2" Equipo
    Equipo "1" *-- "3" Personaje
    Jugador --> Equipo : controla
    Jugador ..> Accion : propone
    Combate ..> Accion : aplica
    Personaje ..> Golpe : crea
    EscenaCombate *-- Combate
    EscenaCombate *-- "2" Jugador
    Portada ..> EscenaCombate : switch
    EscenaCombate ..> Pausa : push
    EscenaCombate ..> Resultado : switch
```

Cómo leerlo: `<<abstracta>>` y el `*` marcan la clase y el método abstractos, y
lo subrayado son atributos de clase;
`<|--` es herencia («un Mago **es un** Personaje»), `*--` es
composición («un Combate **tiene** dos Equipos y desaparecen con él»), `-->` es
una referencia que se guarda y `..>` es «usa o crea».

### 4.2 Por qué existe cada clase

| Clase | La regla que la exige | Qué tiene y por qué |
| --- | --- | --- |
| `Personaje` | Todos tienen vida, ataque y defensa, y reciben daño igual. | El daño básico (`ataque − defensa`, mínimo 5), cómo se recibe un golpe y cómo cuenta defenderse. Es **abstracta** por un único método, `habilidad` (ver abajo); su `daño_contra` sí es concreto, porque es la regla general. |
| `Guerrera`, `Mago`, `Arquera` | Cada uno ataca distinto y tiene su habilidad. | Solo lo que cambia: su `daño_contra`, su `habilidad` y dos atributos de clase que el menú necesita, `HABILIDAD` (el nombre) y `APUNTA` (si pide objetivo). Sus cifras van en `super().__init__(...)`. `golpear` (en la base) lo usan `atacar` y la Tormenta, que no pasa por `daño_contra`. |
| `Golpe` | La pantalla tiene que contar qué pasó; el resultado, quién hizo más daño. | Los cuatro datos de un golpe. `@dataclass` porque solo guarda datos. |
| `Accion` | El turno es «quién, qué y a quién», y lo puede decidir una persona o la máquina. | Los tres datos de la decisión. Es lo único que el jugador le pasa al combate. |
| `Equipo` | No repetir personaje, la Guardia y perder cuando no queda nadie. | `ultimo`, `guardia`, `vivos()` y `derrotado`: el estado de cada bando. |
| `Combate` | Turnos, objetivos válidos, recargas y final. | Las reglas del turno. No dibuja ni lee teclas, así que se prueba con `pytest`. `prever` prueba una acción en una copia (`copy.deepcopy`): la usan la máquina para decidir y la pantalla para enseñar el daño antes de confirmar. |
| `Jugador` | Las dos personas y la máquina se turnan igual. | `equipo` y `accion` (comunes) y tres métodos que por defecto no hacen nada. La escena los llama siempre, sin preguntar quién juega. |
| `Humano` | Una persona elige con el menú. | Cambia `tecla`: mueve el menú y, al aceptar el objetivo, rellena `accion`. |
| `Maquina` | La máquina decide sola y se ve qué hace. | Cambia `empezar_turno` (puntúa cada acción con `Combate.prever`, 2.6) y `actualizar` (espera 0,6 s). |
| Escenas | Hay cuatro pantallas. | Objetos con los métodos que PyPex llama (`update`, `draw`, `keypressed`…). No heredan de nada: no comparten código. |

### 4.3 Qué se ve de POO y dónde

| Concepto | Dónde |
| --- | --- |
| **Atributos de clase** | `HABILIDAD` y `APUNTA` en cada personaje y `ESPERA` en `Maquina`: valen igual para todos los objetos de la clase. |
| **Clase y objeto** | Las mismas tres clases crean los seis guardianes; cada objeto lleva su propia vida. |
| **Encapsulamiento** | `_vida` y `_defensa` solo cambian a través de sus propiedades, que las validan: la vida queda entre 0 y `vida_max` y la defensa nunca es negativa. |
| **Decoradores** | `@property` y `@x.setter` en `vida` y `defensa`; `@property` solo de lectura en `vivo`, `derrotado`, `activo` y `ganador`; `@dataclass` en `Golpe` y `Accion`. |
| **Clase abstracta** | `Personaje(ABC)` con `habilidad` como `@abstractmethod`. No se puede crear un «personaje» sin habilidad, y un personaje nuevo que la olvide falla al crearse, no a mitad de combate cuando alguien elige «Habilidad». |
| **Herencia** | Las subclases reutilizan `atacar`, `recibir` y las propiedades sin copiarlas. `Humano` y `Maquina` reutilizan los métodos vacíos de `Jugador` que no necesitan. |
| **`super()`** | En cada constructor, y en `daño_contra`: la Guerrera hace `super().daño_contra(objetivo) * 1.2` y la Arquera dobla el de la base. |
| **Sobrescritura** | `daño_contra` y los métodos de `Jugador`; `habilidad` se implementa en cada subclase. |
| **Polimorfismo** | `Personaje.atacar` llama a `self.daño_contra(objetivo)` y cada clase responde a su manera. `Combate` llama a `personaje.habilidad(...)` y la escena a `jugador.tecla(...)` sin mirar el tipo. Un cuarto personaje no cambia `Combate`. |
| **Composición** | `Combate` tiene dos `Equipo`, cada `Equipo` tiene tres `Personaje` y `EscenaCombate` tiene un `Combate` y dos `Jugador`. |

**Qué es abstracto y qué no, y por qué:**

| | ¿Abstracto? | Motivo |
| --- | --- | --- |
| `Personaje.habilidad` | **Sí** | Todo personaje debe tener una y `Combate` la llama en cualquiera, pero no hay una habilidad general que sirva por defecto. |
| `Personaje.daño_contra` | No | Tiene una regla general (`ataque − defensa`, mínimo 5) que las subclases amplían con `super()`. |
| `Jugador` | No | Sus métodos vacíos son un comportamiento por defecto correcto: a la máquina no le importan las teclas y a la persona no le hace falta esperar. |

**Lo que no ponemos, y por qué:**

- **Getters y setters para todo:** `nombre`, `vida_max` y `ataque` no cambian ni
  se validan, así que son atributos normales. Solo llevan propiedad los que se
  validan (`vida`, `defensa`) o se calculan (`vivo`).
- **Un método `defender()`:** defenderse es poner `defendiendo = True`, y lo hace
  `Combate`.
- **Una clase base para las escenas o una clase `Menu`:** no comparten código.
  El menú son dos atributos de `Humano`.

### 4.4 Esbozo de la clase base y una subclase

```python
from abc import ABC, abstractmethod


class Personaje(ABC):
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
        return max(5, self.ataque - objetivo.defensa)

    def atacar(self, objetivo):
        hecho = objetivo.recibir(self.daño_contra(objetivo))  # polimorfismo
        return Golpe(self, objetivo, hecho, not objetivo.vivo)

    def recibir(self, daño):
        if self.defendiendo:
            daño /= 2
        antes = self.vida
        self.vida -= daño  # pasa por el setter
        return antes - self.vida

    @abstractmethod
    def habilidad(self, combate, objetivo):
        """Cada personaje tiene la suya; devuelve los golpes que da."""


class Guerrera(Personaje):
    def __init__(self):
        super().__init__("Guerrera", 100, 28, 22)

    def daño_contra(self, objetivo):
        return super().daño_contra(objetivo) * 1.2

    def habilidad(self, combate, objetivo):
        combate.activo.guardia = self  # Guardia
        return []
```

Por qué las subclases cambian `daño_contra` y no todo `atacar`, como pide el
enunciado: si cada una copiara `atacar`, las tres repetirían cómo se resta la
vida, cómo cuenta defenderse y cómo se crea el `Golpe`. El polimorfismo sigue
ahí: `atacar` da un resultado distinto según la clase del objeto.

### 4.5 Un turno, paso a paso

```mermaid
sequenceDiagram
    participant E as EscenaCombate
    participant J as Jugador (Humano o Maquina)
    participant C as Combate
    participant P as Personaje (Mago)
    participant O as Objetivo
    E->>J: empezar_turno(combate)
    loop cada fotograma
        E->>J: actualizar(dt) / tecla(nombre)
    end
    J-->>E: accion lista
    E->>C: aplicar(accion)
    C->>P: atacar(objetivo)
    P->>P: daño_contra(objetivo)
    P->>O: recibir(daño)
    O-->>P: daño hecho
    P-->>C: Golpe
    C-->>E: [Golpe]
    E->>E: animación y texto
    E->>C: ¿ganador?
```

Los modos de 1 y 2 jugadores son la misma escena con otros objetos:

```python
jugadores = [Humano(izquierda), Maquina(derecha)]  # 1 jugador
jugadores = [Humano(izquierda), Humano(derecha)]   # 2 jugadores
```

Las escenas se pasan a `px.scene.switch(...)` o `px.scene.push(...)` como
objetos. PyPex solo busca métodos con los nombres de siempre, así que el juego
sigue la forma normal del motor (D-022): la POO es una decisión del juego, no una
obligación de PyPex.

### 4.6 Archivos

| Archivo | Contiene | Usa PyPex |
| --- | --- | --- |
| `personajes.py` | `Personaje`, `Guerrera`, `Mago`, `Arquera`, `Golpe` | No |
| `combate.py` | `Equipo`, `Accion`, `Combate` | No |
| `jugadores.py` | `Jugador`, `Humano`, `Maquina` | No |
| `escenas.py` | `Portada`, `EscenaCombate`, `Pausa`, `Resultado` | Sí |
| `main.py` | `load()` y `px.run(...)` | Sí |
| `assets/hacer_arte.py` | Genera los sprites en pixel art | Solo para guardar los PNG |
| `sounds/hacer_sonidos.py` | Genera los efectos | No |

Las reglas (los tres primeros) no importan `pypex`: se pueden leer, probar y
reutilizar en un curso sin saber nada del motor.

## 5. Presentación

- **Resolución:** 640×360 lógica, ampliada ×2 con píxeles nítidos, como Noche de
  titanes.
- **Composición:** el bando de la izquierda mira a la derecha y el otro al
  revés, cada uno con sus colores. Los personajes, escalonados en diagonal, no
  se tapan. El menú del turno va en una franja de abajo.
- **Movimiento:** quien ataca se lanza hacia delante y vuelve; los rayos
  de la Tormenta caen sobre el otro bando y las flechas cruzan la pantalla; el objetivo parpadea y salta
  el número de daño. Una sacudida breve en los derribos.
- **Lectura:** el personaje elegido lleva un marco; los objetivos válidos se
  marcan y los no válidos (por la Guardia) aparecen apagados. La recarga se
  dibuja como un reloj junto al retrato. El color nunca es la única señal: hay
  también forma y texto.
- **Sonido:** espada, fuego, flecha, golpe recibido, derribo y fanfarria final,
  generados con un script.

## 6. Pruebas

- **Reglas:** el daño de cada pareja de la tabla 2.2, la vida entre 0 y 100, la
  defensa nunca negativa, Defender a la mitad, la Guardia y los objetivos, la
  recarga, no repetir personaje y el final del combate.
- **Polimorfismo y abstracción:** `Personaje(...)` y una subclase sin `habilidad`
  no se pueden crear (`TypeError`); un cuarto personaje de prueba funciona en
  `Combate` sin cambiarlo.
- **Máquina:** con las mismas jugadas, dos combates terminan igual; contra sí
  misma, termina siempre en menos de 80 turnos.
- **El juego entero:** `pypex run games/guardianes --headless --press ...` juega
  un combate desde la portada; `pypex doctor` sin errores.

## 7. Qué cambia respecto al enunciado del ejercicio

| El enunciado pide | Aquí | Por qué |
| --- | --- | --- |
| Getters y setters | Propiedades de Python (`@property`) | Es la forma de Python: se leen como atributos y validan igual. |
| Subclases que sobrescriben `atacar` | Subclases que sobrescriben `daño_contra`, que usa `atacar` | Sin copiar tres veces la parte común; el polimorfismo se mantiene (4.4). |
| Combate de dos personajes | Dos equipos de tres | Con uno contra uno, la partida se decide sola en pocos turnos. Con tres hay decisiones: a quién proteger, a quién rematar. |
| El juego imprime el resultado de cada ataque | Una línea en pantalla y animaciones | Es un juego, no un programa de consola; el registro se puede imprimir igual en las pruebas. |
| Vida entre 0 y 100 validada por un setter | Igual | Se mantiene. |
| Las tres reglas de daño | Iguales | Se mantienen y son el centro del equilibrio (2.2). |

## 8. Fuera de esta primera versión

Elegir otros personajes o repetirlos, subir de nivel, objetos, más dificultades
de la máquina, un tutorial paso a paso y la versión para el navegador. Cualquiera
cabe después sin cambiar la estructura: un personaje nuevo es una subclase más, y
una dificultad nueva, otra subclase de `Jugador`.
