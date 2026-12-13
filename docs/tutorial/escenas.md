# Organizar un juego en escenas

Cuando un juego crece, un solo `main.py` se llena de `if state == ...`. Esta
guía enseña a dividirlo en **escenas**: un archivo por pantalla (título,
partida, pausa, resultado), cada uno con las mismas funciones que ya conoces.
Es nuevo en PyPex 0.5 y es **opcional**: un juego de un solo archivo sigue
funcionando igual.

Necesitas haber hecho el [tutorial de Invasores](README.md) o, al menos, la
[guía de inicio rápido](../inicio-rapido.md). La segunda parte usa
[Fortín](fortin.md).

## Por qué

El paso 7 del tutorial de Fortín es el juego completo en
[un archivo de unas 670 líneas](../../examples/tutorial_fortin/paso7_juego.py).
Tiene seis pantallas guardadas en una variable de texto, y cada función tiene
que preguntar en cuál está:

```python
def keypressed(key):
    if key == "escape":
        if state in ("build", "wave"):
            pause()
        elif state == "pause":
            resume()
        elif state in ("title", "result"):
            px.quit()
```

Hay 19 preguntas así repartidas por `update`, `draw`, `keypressed` y
`mousepressed`, y la pausa tiene que recordar a mano de dónde venía
(`paused_from`). Con escenas, cada pantalla es un archivo que solo se ocupa de
sí misma.

## La idea: una escena es un archivo con las funciones de siempre

Un juego con escenas se ve así. Es el ejemplo de
[`examples/escenas/`](../../examples/escenas/), un juego de recoger monedas en
20 segundos:

```text
escenas/
  main.py        arranca y abre el título
  titulo.py      «Pulsa Intro para jugar»
  juego.py       la partida
  pausa.py       se pone encima de la partida
  resultado.py   las monedas que has cogido
  estado.py      lo que comparten: el récord
```

Pruébalo con `pypex run examples/escenas`.

`main.py` ya no tiene `update` ni `draw`. Solo abre la primera escena:

```python
import pypex as px
import titulo


def load():
    px.scene.switch(titulo)


px.run("Escenas", 640, 480)
```

`titulo.py` es como un juego pequeño: dibuja y escucha el teclado. Para pasar
a otra pantalla llama a `px.scene.switch`:

```python
def keypressed(key):
    if key == "return":
        px.scene.switch(juego, segundos=20)
    elif key == "escape":
        px.quit()
```

Lo que pongas después de la escena (`segundos=20`) le llega a su función
`enter`, que PyPex llama cada vez que la escena empieza. Así se prepara una
partida nueva:

```python
def enter(segundos):
    """Cada vez que empieza una partida; «segundos» llega de switch()."""
    global x, y, coins, points, time_left
    x, y = 300, 220
    coins = [new_coin() for _ in range(5)]
    points, time_left = 0, segundos
```

## Pausa: una escena encima de otra

`switch` cambia de escena: la anterior se quita. `push` pone una escena
**encima** de la actual, que se queda debajo congelada:

```python
def keypressed(key):
    if key == "escape":
        px.scene.push(pausa)   # la partida se queda debajo, congelada
```

Mientras la pausa está arriba, la partida no recibe `update` ni teclas, pero
**se sigue dibujando** debajo. Por eso la pausa solo dibuja un velo
semitransparente y el texto. `px.scene.pop()` la quita, y la partida sigue
justo donde estaba:

```python
def keypressed(key):
    if key == "escape":
        px.scene.pop()         # la partida sigue justo donde estaba


def draw():
    px.graphics.set_color(0, 0, 0, 0.6)
    px.graphics.rectangle("fill", 0, 0, 640, 480)
    px.graphics.set_color(1, 1, 1)
    px.graphics.printf("PAUSA", 0, 220, 640, "center")
```

## Las reglas, en una tabla

| Qué | Cómo |
| --- | --- |
| `px.scene.switch(escena, ...)` | Quita todas las escenas y pone esta. Lo de después de la escena va a su `enter`. |
| `px.scene.push(escena, ...)` | Pone esta encima de la actual, que se congela. |
| `px.scene.pop()` | Quita la de arriba; la de debajo sigue. |
| `px.scene.current()` | La escena de arriba (o `None` si el juego no usa escenas). |
| `update` y teclado/ratón | Solo para la escena de arriba. |
| `draw` | Todas, de abajo arriba. Cada una empieza sin el desplazamiento de cámara de la anterior. |
| `load()` | Una sola vez por escena, la primera vez que se usa: carga ahí sus imágenes. |
| `enter(...)` | Cada vez que se pone arriba con `switch` o `push`. |
| `leave()` | Cuando se quita con `switch` o `pop`. |
| `pause()` / `resume()` | Cuando otra escena se pone encima / cuando vuelve a quedar arriba. |

Todas son opcionales. Una escena puede ser un archivo (un módulo), un
diccionario de funciones o un objeto con métodos, como el juego en `px.run`.
Las funciones de `main.py`, si las tiene, se siguen llamando antes que las de
la escena.

## Compartir datos entre escenas

El récord lo necesitan el título y el resultado. Va en su propio archivo,
`estado.py`:

```python
record = 0   # la mejor puntuación desde que se abrió el juego
```

Cada escena lo usa con `import estado` y `estado.record`:

```python
def enter(points):
    global final
    final = points
    estado.record = max(estado.record, points)
```

**Cuidado:** con `from estado import record`, la escena se lleva una copia
del número en ese momento y no ve los cambios de las demás. Para lo que cambia,
usa siempre `import estado`. Para lo que no cambia (medidas, tablas de reglas),
`from datos import ...` va bien.

Dos escenas pueden importarse entre sí (el título importa la partida y el
resultado importa el título): Python lo admite porque solo usan la otra escena
dentro de sus funciones, no al importar.

## Fortín, organizado en escenas

[`games/defense/`](../../games/defense/) es el mismo juego que el paso 7 del
tutorial, repartido así:

| Antes (`state`) | Después |
| --- | --- |
| `"title"` | `titulo.py` |
| `"build"` y `"wave"` | `partida.py`, con su propia variable `phase` |
| `"pause"` | `pausa.py`, con `px.scene.push` |
| `"map_done"` | `mapa_superado.py`, con `px.scene.push` |
| `"result"` | `resultado.py`, con `px.scene.push(resultado, won=...)` |
| Constantes y tablas | `datos.py` |
| Imágenes, sonidos y fuentes | `recursos.py`, cargados en `main.load()` |
| Puntos y mapa actual | `estado.py` |
| Botones y velo | `interfaz.py` |

El `keypressed` de la partida ya no pregunta en qué pantalla está:

```python
def keypressed(key):
    if key == "escape":
        px.scene.push(pausa)
    elif key in ("1", "2"):
        choose(("ballesta", "bombarda")[int(key) - 1])
    elif key == "space":
        start_wave()
    elif key == "f":
        toggle_fast()
```

Cuando termina la última oleada, la partida pone encima la escena que toca:

```python
    estado.score += lives * POINTS_PER_LIFE
    if estado.map_number < MAPS:
        px.scene.push(mapa_superado)
    else:
        px.scene.push(resultado, won=True)
```

La partida usa `pause` y `resume` para saber si tiene otra escena encima y no
dibujar entonces la torre bajo el puntero ni los botones del panel:

```python
def pause():
    """Otra escena se ha puesto encima: sin vista previa ni botones del panel."""
    global covered
    covered = True


def resume():
    global covered
    covered = False
```

Y la pausa ya no necesita recordar de dónde venía: `Continuar` es
`px.scene.pop`.

```python
    buttons = [
        interfaz.new_button("Continuar", 240, 200, 160, 44, px.scene.pop),
        interfaz.new_button("Reiniciar mapa", 240, 256, 160, 44, restart_map),
        interfaz.new_button("Volver al inicio", 240, 312, 160, 44, lambda: px.scene.switch(titulo)),
    ]
```

Las imágenes se cargan una sola vez, en `main.py`, y todas las escenas las
usan desde `recursos`:

```python
def load():
    recursos.load()
    px.scene.switch(titulo)
```

El resultado: `main.py` tiene 40 líneas y la escena más grande, la partida,
unas 500. Ninguna función pregunta ya en qué pantalla está el juego: de las 19
preguntas por `state` quedan 4 por la fase de la partida (preparación u
oleada), que es asunto suyo.

## Errores frecuentes

| Mensaje | Qué pasa |
| --- | --- |
| `se recibió la clase Pausa. Pasa un objeto: Pausa().` | Con escenas hechas con clases, `switch` y `push` reciben un objeto, no la clase. |
| `px.scene.pop() necesita una escena debajo` | Se llamó a `pop` sin un `push` antes. Para cambiar de pantalla, usa `switch`. |
| `update debe recibir dt (escribe def update(dt):)` | Las funciones de una escena reciben lo mismo que las del juego. |
| `px.scene.switch solo funciona con el juego en marcha` | Se cambió de escena al importar un archivo. Hazlo en `load()` o después. |
| El juego abre las escenas de otro juego | Dos juegos con archivos del mismo nombre (`titulo.py`) en el mismo programa de Python. Ejecuta cada juego por separado con `pypex run`. |

`pypex doctor` revisa también las escenas: busca cada `px.scene.switch(...)`
y `px.scene.push(...)` y comprueba las funciones de esos archivos.
