# Referencia de la API de PyPex

Todo lo que ofrece PyPex de 0.1 a 0.15, con un ejemplo por función. Para
empezar, la [guía de inicio rápido](inicio-rapido.md); para aprender desde cero,
el [tutorial de Invasores](tutorial/README.md)
y sigue con los de [Brinco](tutorial/brinco.md) y
[Fortín](tutorial/fortin.md). El comportamiento
exacto (orden del fotograma, errores, casos límite) está en el
[contrato de la API](contrato-api.md).

**Novedades de 0.15**: [repetición de teclas](#pxkeyboardset_key_repeatenabled), mover el puntero y [cursor con imagen](#pxmouse), y [partículas](#partículas) que cambian de tamaño y de color, giran, se frenan y salen solas.

**Novedades de 0.14**: [`pypex mcp`](#pypex-mcp), un servidor para que un
agente de IA consulte la API, cree, revise y ejecute juegos;
[`pypex run --press`](#pypex-run) simula teclas, y `pypex new` añade `AGENTS.md`.

**Novedades de 0.13**: [`px.input`](#pxinput) reúne teclado, ratón y mando
por acción; los bucles cambian de tono mientras suenan, las formas admiten
`group=`, `raycast` puede ignorar un grupo y el ratón tiene cursores del sistema.

**Novedades de 0.12**: [`draw(..., centered=True)`](#imágenes),
[muelles y motores](fisica.md#muelles-y-motores) en `px.physics` y un octavo
juego, [Polvareda](tutorial/polvareda.md).

**Novedades de 0.11**: [física](#pxphysics) (`px.physics`: cuerpos, choques,
bisagras y cuerdas) y [teñir imágenes](#imágenes) con `draw(..., color=)`. Y un
séptimo juego con tutorial, [Luciérnaga](tutorial/luciernaga.md), un pinball.

**Novedades de 0.10**: [formas](#formas) nuevas (`polygon`, `ellipse`, `arc`,
`points`), [cámara](#cámara) con zoom y giro (`rotate`, `scale`), [canvas](#canvas-dibujar-en-una-imagen)
y `get_pixel`, [audio](#pxaudio) en streaming con paneo y tono, [`px.math`](#pxmath)
con ruido, ratón atrapado y relativo y `mousemoved` en [`px.mouse`](#pxmouse),
portapapeles en [`px.system`](#pxsystem) y vibración en [`px.gamepad`](#pxgamepad).
Y un sexto juego, [The Blood Hunt](tutorial/blood.md), con su tutorial.

**Novedades de 0.9**: un argumento del tipo equivocado produce siempre
`TypeError` (D-063); ver [Reglas comunes](contrato-api.md#reglas-comunes) en el contrato. Y un
quinto juego con tutorial, [Noche de titanes](tutorial/titanes.md).

**Novedades de 0.8**: [ventana ampliada y nítida](#una-ventana-más-grande-y-nítida)
(`px.window.set_scale`), [ocultar el puntero](#pxmouse)
(`px.mouse.set_visible`) y [física](fisica.md), un extra opcional
que también se exporta.

**Novedades de 0.7**: [guardar partidas](#pxsave)
(`px.save`), [mandos](#pxgamepad) (`px.gamepad`), [sistema](#pxsystem)
(`px.system`), [grosor de línea, recorte y modos de mezcla](#grosor-recorte-y-mezcla) en
`px.graphics`, y el icono y el tamaño de la pantalla en
[`px.window`](#pxwindow).

**Novedades de 0.6**: [ventana](#pxwindow) (`px.window`: pantalla completa,
título, tamaño), [tiempo](#pxtimer) (`px.timer`), imágenes que giran y se
escalan con `draw`, las funciones `textinput`, `wheelmoved` y `quit`, y
[`pypex export`](#pypex-export) para compartir el juego sin Python; ver
[Publica tu juego](publica-tu-juego.md).

**Novedades de 0.5**: [escenas](#pxscene) (`px.scene.switch`, `push`, `pop`)
para repartir un juego en un archivo por pantalla; ver la
[guía de escenas](tutorial/escenas.md).

**Novedades de 0.4**: el [comando `pypex`](#el-comando-pypex) (`new`, `run`,
`doctor`, `version`) y mensajes de error que señalan el archivo y la línea de
tu juego. La API del juego no cambia.

**Novedades de 0.3**: ratón (`px.mouse`, `mousepressed`,
`mousereleased`), las formas `circle` y `line`, la búsqueda de caminos
(`level.find_path`), las partículas (`new_particle_system`) y dos ayudas para
interfaces: `printf` y `Rect.contains`.

**Novedades de 0.2** (probadas en Linux): sonido (`px.audio`),
mapas de mosaicos (`px.tilemap`, con `move` para chocar con el escenario),
cámara (`px.graphics.translate`, `push`, `pop`, `origin`) y animaciones
(`px.graphics.new_quad` y los argumentos `quad` y `flip_x` de `draw`). El resto
es de 0.1.

```python
import pypex as px
```

| Nombre | Qué es |
| --- | --- |
| [`px.run`](#pxrun) | Abre la ventana y ejecuta el juego. |
| [`px.quit`](#pxquit) | Cierra el juego. |
| [Funciones del juego](#funciones-que-escribes-tú) | `load`, `update`, `draw`, `keypressed`, `keyreleased`, `mousepressed`, `mousereleased`, `textinput`, `wheelmoved`, `quit`, `gamepadpressed`… |
| [`px.keyboard`](#pxkeyboard) | Teclado. |
| [`px.input`](#pxinput) | Acciones que reúnen teclado, ratón y mando (desde 0.13). |
| [`px.mouse`](#pxmouse) | Ratón (desde 0.3). |
| [`px.graphics`](#pxgraphics) | Dibujo, imágenes, fuentes y texto. |
| [`px.audio`](#pxaudio) | Efectos de sonido y música. |
| [`px.tilemap`](#pxtilemap) | Niveles hechos de casillas, escritos como texto. |
| [`px.Rect`](#pxrect) | Rectángulos para detectar choques. |
| [`px.scene`](#pxscene) | Escenas: un archivo por pantalla (desde 0.5). |
| [`px.window`](#pxwindow) | Pantalla completa, título y tamaño (desde 0.6). |
| [`px.timer`](#pxtimer) | Tiempo de juego y FPS (desde 0.6). |
| [`px.save`](#pxsave) | Guardar partidas y opciones (desde 0.7). |
| [`px.gamepad`](#pxgamepad) | Mandos de juego (desde 0.7). |
| [`px.system`](#pxsystem) | Sistema operativo, abrir enlaces (desde 0.7) y portapapeles (desde 0.10). |
| [`px.math`](#pxmath) | Ruido suave para generar mundos (desde 0.10). |
| [`pypex`](#el-comando-pypex) | El comando para crear, ejecutar y revisar juegos (desde 0.4). |

## Funciones que escribes tú

Defínelas en tu archivo con estos nombres; todas son opcionales.

| Función | Cuándo la llama PyPex |
| --- | --- |
| `load()` | Una vez, con la ventana ya abierta. Carga aquí imágenes y fuentes. |
| `update(dt)` | Cada fotograma. `dt` son los segundos desde el anterior (máximo 0,1). |
| `draw()` | Cada fotograma, después de `update`, con la pantalla ya limpia. |
| `keypressed(key)` | Al pulsar una tecla. `key` es su nombre: `"space"`, `"a"`, `"escape"`… |
| `keyreleased(key)` | Al soltarla. También se llama si la ventana pierde el foco. |
| `mousepressed(x, y, button)` | Al pulsar un botón del ratón en `(x, y)`. `button`: 1 izquierdo, 2 derecho, 3 central. |
| `mousereleased(x, y, button)` | Al soltarlo. |
| `mousemoved(x, y, dx, dy)` | Desde 0.10. Al mover el ratón: `(x, y)` es dónde está y `(dx, dy)` cuánto se movió. |
| `textinput(text)` | Desde 0.6. Al escribir: `text` es lo escrito, con mayúsculas, acentos y `ñ`. Para pedir un nombre. |
| `wheelmoved(x, y)` | Desde 0.6. Al mover la rueda del ratón: `y` es 1 hacia arriba y -1 hacia abajo. |
| `quit()` | Desde 0.6. Al cerrar el juego. Sirve para guardar. Si devuelve `True`, el juego **no** se cierra. |
| `gamepadpressed(gamepad, button)` | Desde 0.7. Al pulsar un botón de un mando: `gamepad` es su número (1, 2…), `button` su nombre (`"a"`, `"start"`…; ver [`px.gamepad`](#pxgamepad)). |
| `gamepadreleased(gamepad, button)` | Desde 0.7. Al soltarlo. |
| `gamepadadded(gamepad)`, `gamepadremoved(gamepad)` | Desde 0.7. Al conectar o desconectar un mando. Los ya conectados al empezar también avisan con `gamepadadded`. |

Orden de cada fotograma: teclas, ratón y mandos → `update(dt)` → limpiar pantalla → `draw()` →
mostrar. El juego va a unos 60 fotogramas por segundo.

```python
def keypressed(key):
    if key == "escape":
        px.quit()
```

Para escribir un nombre, usa `textinput` para las letras y `keypressed` para
borrar:

```python
nombre = ""

def textinput(text):
    global nombre
    nombre += text

def keypressed(key):
    global nombre
    if key == "backspace":
        nombre = nombre[:-1]
```

## `px.run`

```python
px.run(title="PyPex", width=800, height=600, *, game=None, root=None)
```

Abre una ventana de `width`×`height` píxeles, llama a `load()` y repite los
fotogramas hasta que se cierre. Pon la llamada al final del archivo.

- Busca tus funciones en el archivo que llama a `run`. Con `game=` puedes
  indicar otro módulo, un diccionario o un objeto que las tenga.
- Las rutas de imágenes y fuentes son relativas a la carpeta de ese archivo. Si
  pasas un objeto de una clase tuya, a la del archivo donde escribiste la clase.
  `root=` indica otra carpeta.

```python
px.run("Mi juego", 640, 480)
```

## `px.quit`

```python
px.quit()
```

Cierra el juego al terminar el fotograma actual. Cerrar la ventana hace lo
mismo.

## `px.keyboard`

### `px.keyboard.is_down(*keys)`

`True` si alguna de las teclas indicadas está pulsada en este momento. Úsalo
para acciones continuas, como moverse. Para algo que debe ocurrir una vez por
pulsación, usa `keypressed(key)`.

```python
if px.keyboard.is_down("left", "a"):
    x -= 200 * dt
```

**Nombres de tecla:** letras (`"a"`–`"z"`), dígitos (`"0"`–`"9"`), `"f1"`–`"f12"`,
`"left"`, `"right"`, `"up"`, `"down"`, `"space"`, `"return"` (o `"enter"`),
`"escape"` (o `"esc"`), `"tab"`, `"backspace"`, `"delete"`, `"insert"`, `"home"`,
`"end"`, `"pageup"`, `"pagedown"`, `"shift"`, `"ctrl"`, `"alt"` (y `"lshift"`,
`"rshift"`, etc.), y signos: `"minus"`, `"plus"`, `"equals"`, `"comma"`,
`"period"`, `"slash"`, `"backslash"`, `"semicolon"`, `"apostrophe"`,
`"leftbracket"`, `"rightbracket"`, `"grave"`. Un nombre desconocido produce
un error que lo indica.

### `px.keyboard.set_key_repeat(enabled)`

Desde 0.15. Con `True`, mantener una tecla vuelve a llamar a `keypressed`:
la primera vez a los 0,4 s y después unas 25 veces por segundo. Sirve para
recorrer un menú o borrar texto sin soltar la tecla. Las acciones de
`px.input` no se repiten. `has_key_repeat()` dice si está activa; cada partida
empieza sin ella.

```python
def load():
    px.keyboard.set_key_repeat(True)

def keypressed(key):
    global opcion
    if key == "down":
        opcion = (opcion + 1) % len(opciones)   # mantener baja por la lista
```

## `px.input`

Desde 0.13. En `load()`, asocia controles a nombres del juego:

```python
def load():
    px.input.bind("saltar", "space", "pad:a")
    px.input.bind("izquierda", "left", "a", "pad:leftx-")
    px.input.bind("derecha", "right", "d", "pad:leftx+")

def update(dt):
    x += px.input.get_axis("izquierda", "derecha") * 200 * dt

def actionpressed(action):
    if action == "saltar":
        saltar()
```

`bind` añade controles; `unbind(action, *controls)` los quita (sin controles, quita la acción). `get_bindings(action)` devuelve una copia para mostrar o cambiar los controles; `clear()` los borra todos. `is_down(action)` consulta si está pulsada y `get_value(action)` da su intensidad entre 0 y 1. Teclas y botones dan 0 o 1; palancas y gatillos son graduales y cuentan como pulsados desde 0,5.

Usa nombres de tecla (`"space"`), botones del ratón (`"mouse:1"`), botones de cualquier mando (`"pad:a"`) o de uno concreto (`"pad2:a"`), palancas con sentido (`"pad:leftx+"` o `"pad:leftx-"`) y gatillos (`"pad:triggerright"`). `actionpressed` y `actionreleased` llegan al juego y a la escena activa. Cada partida empieza sin acciones; asócialas en `load()`.

## `px.mouse`

Desde 0.3. Los botones se numeran así: **1 izquierdo, 2 derecho,
3 central**.

| Función | Qué hace |
| --- | --- |
| `get_position()` | Dónde está el puntero: `(x, y)` en píxeles de la ventana. |
| `get_x()`, `get_y()` | Cada coordenada por separado. |
| `is_down(*buttons)` | `True` si alguno de esos botones está pulsado. |
| `set_visible(visible)` | Desde 0.8. `False` oculta el puntero del sistema: para dibujar un cursor propio o mientras se juega con mando. Cada partida empieza con él a la vista. |
| `set_cursor(cursor, x=0, y=0)` | Desde 0.13. Cambia el cursor del sistema: `"arrow"`, `"hand"`, `"crosshair"`, `"ibeam"` o `"wait"`. Desde 0.15, también una imagen: `set_cursor(px.graphics.new_sprite("mira.png"), 7, 7)`, con la punta en el píxel `(7, 7)` de la imagen; se amplía con `px.window.set_scale`. Cada partida vuelve a `"arrow"`. |
| `set_position(x, y)` | Desde 0.15. Lleva el puntero a ese punto del juego, por ejemplo al centro al empezar a apuntar. En algunos sistemas (Wayland) no se mueve. |
| `is_visible()` | Desde 0.8. `True` si el puntero del sistema se ve. |
| `set_grabbed(grabbed)`, `is_grabbed()` | Desde 0.10. `True` no deja que el puntero salga de la ventana. |
| `set_relative_mode(enabled)`, `get_relative_mode()` | Desde 0.10. `True` oculta el puntero y lo deja sin bordes: solo cuenta cuánto se mueve, en `mousemoved`. Para girar o arrastrar sin chocar con el borde de la ventana. Devuelve `False` si el equipo no lo admite. |

Para reaccionar a **un clic**, usa `mousepressed`; para algo que dura
**mientras se mantiene** el botón, `is_down`:

```python
def mousepressed(x, y, button):
    if button == 1:
        col, row = level.cell_at(x, y)        # casilla bajo el puntero
        level.set(col, row, "T")

def draw():
    x, y = px.mouse.get_position()
    px.graphics.set_color(1, 1, 1, 0.3)
    px.graphics.circle("line", x, y, 96)       # alcance bajo el puntero
```

Si usas cámara, la posición es de la ventana: suma el desplazamiento de la
cámara para saber qué hay debajo en el nivel (`x + camera_x`).

Para **arrastrar el mapa** con el botón derecho (como en
`examples/cuevas`):

```python
def mousepressed(x, y, button):
    global dragging
    if button == 2:
        dragging = True
        px.mouse.set_relative_mode(True)       # si el equipo no puede, arrastra igual

def mousereleased(x, y, button):
    global dragging
    if button == 2:
        dragging = False
        px.mouse.set_relative_mode(False)

def mousemoved(x, y, dx, dy):
    global camera_x, camera_y
    if dragging:
        camera_x -= dx                         # el mapa va al revés que el ratón
        camera_y -= dy
```

## `px.graphics`

Solo funciona con el juego en marcha: carga recursos en `load()` y dibuja en
`draw()`. Los colores van de `0` a `1`: `(1, 0, 0)` es rojo.

### Colores

| Función | Qué hace |
| --- | --- |
| `set_color(r, g, b, a=1)` | Color de lo que se dibuje después (formas y texto). Las imágenes no cambian: se tiñen con [`draw(..., color=)`](#imágenes). Con `a` menor que 1 es semitransparente: sirve para oscurecer la pantalla bajo un mensaje. |
| `set_background_color(r, g, b)` | Color con el que se limpia la pantalla en cada fotograma. Negro por defecto. |
| `clear()` | Rellena la pantalla en ese momento con el color de fondo; `clear(r, g, b)`, con ese color. |

```python
px.graphics.set_color(1, 0.8, 0.3)
px.graphics.rectangle("fill", 10, 10, 50, 20)
```

### Formas

`rectangle(mode, x, y, width, height)` dibuja un rectángulo relleno
(`"fill"`) o solo su borde (`"line"`). `(x, y)` es la esquina superior
izquierda.

```python
px.graphics.rectangle("line", 40, 40, 560, 400)
```

Desde 0.3 hay también círculos y líneas:

| Función | Qué dibuja |
| --- | --- |
| `circle(mode, x, y, radius)` | Círculo relleno o su borde, con centro en `(x, y)`. |
| `line(x1, y1, x2, y2)` | Línea de un píxel entre dos puntos. |

```python
px.graphics.set_color(0.2, 1, 0.4, 0.25)   # verde semitransparente
px.graphics.circle("fill", 200, 150, 96)
px.graphics.set_color(1, 1, 1)
px.graphics.line(200, 150, 260, 120)
```

Desde 0.10, cuatro formas más:

| Función | Qué dibuja |
| --- | --- |
| `polygon(mode, vertices)` | Un polígono: `[x1, y1, x2, y2, x3, y3, …]` o `[(x1, y1), (x2, y2), …]`, al menos tres puntos. Naves, rocas, formas de física. |
| `ellipse(mode, x, y, radius_x, radius_y)` | Una elipse con centro en `(x, y)`. |
| `arc(mode, x, y, radius, start, end)` | Un trozo de círculo, de `start` a `end` en radianes (0 a la derecha, `math.pi / 2` abajo). Con `"fill"`, un quesito: barras de carga circulares, conos de visión. Con `"line"`, solo la curva. |
| `points(vertices)` | Un píxel en cada punto: estrellas, lluvia. |

```python
px.graphics.polygon("fill", [(18, 0), (-12, -10), (-6, 0), (-12, 10)])   # una nave
px.graphics.arc("fill", 40, 40, 16, -math.pi / 2, -math.pi / 2 + progress * 2 * math.pi)
```

`pypex run examples/formas` las enseña todas.

### Grosor, recorte y mezcla

Desde 0.7.

| Función | Qué hace |
| --- | --- |
| `set_line_width(width)`, `get_line_width()` | Grosor en píxeles de `line` y de los bordes (`"line"`) de `rectangle` y `circle`. Empieza en 1 y dura hasta que lo cambies. |
| `set_scissor(x, y, width, height)` | Solo se dibuja dentro de ese rectángulo de la pantalla (sin contar `translate`). `set_scissor()` lo quita. Para listas que se desplazan y minimapas. |
| `set_blend_mode(mode)`, `get_blend_mode()` | Cómo se mezcla lo que dibujas con lo que hay: `"alpha"` (normal), `"add"` (suma luz: fuego, disparos, brillos), `"multiply"` (oscurece: sombras) o `"replace"` (copia sin mezclar). Vale para imágenes, formas, texto y partículas. |

El recorte y el modo de mezcla vuelven a lo normal al empezar cada fotograma.

```python
def draw():
    px.graphics.set_blend_mode("add")      # las chispas se suman y brillan
    px.graphics.draw(chispas)
    px.graphics.set_blend_mode("alpha")

    px.graphics.set_scissor(20, 60, 200, 300)   # la lista no se sale del panel
    for i, linea in enumerate(lineas):
        px.graphics.print(linea, 30, 70 + i * 20 - desplazamiento)
    px.graphics.set_scissor()
```

### Imágenes

| Función | Qué hace |
| --- | --- |
| `new_sprite(path)` | Carga una imagen (PNG, JPG…) y devuelve un sprite con `.width`, `.height` y `.path` (solo se pueden leer). |
| `draw(sprite, x, y)` | Dibuja el sprite con su esquina superior izquierda en `(x, y)`; sin `x` ni `y`, en `(0, 0)`. Respeta la transparencia. También dibuja partículas (ver [Partículas](#partículas)). Admite además `quad=` y `flip_x=` (ver [Animaciones](#animaciones)). |

```python
def load():
    global nave
    nave = px.graphics.new_sprite("assets/player.png")

def draw():
    px.graphics.draw(nave, 300, 420)
```

**Girar y escalar** (desde 0.6). `draw` acepta, por nombre:

| Opción | Qué hace |
| --- | --- |
| `angle` | Gira la imagen, en radianes, en el sentido de las agujas del reloj. `math.pi` es media vuelta. |
| `scale_x`, `scale_y` | La amplía: `scale_x=2` la dibuja al doble. Si no das `scale_y`, vale lo mismo que `scale_x`. Un número negativo la refleja. |
| `origin_x`, `origin_y` | El punto de la imagen que se coloca en `(x, y)` y alrededor del que gira. Por defecto, la esquina de arriba a la izquierda. |

**Por el centro** (desde 0.12). `centered=True` coloca en `(x, y)` el centro de
la imagen, o del recorte de `quad=`, y la gira alrededor de él. Equivale a dar
la mitad del ancho y del alto en `origin_x` y `origin_y`:

```python
px.graphics.draw(nave, x, y, angle=giro, centered=True)
```

Para que una torre gire sobre su centro y apunte al ratón:

```python
import math

def draw():
    mx, my = px.mouse.get_position()
    angulo = math.atan2(my - 200, mx - 300)
    px.graphics.draw(torre, 300, 200, angle=angulo,
                     origin_x=torre.width / 2, origin_y=torre.height / 2)
```

La imagen sin girar debe mirar a la derecha: el ángulo 0 apunta a la derecha
y `math.pi / 2`, hacia abajo.

**Teñir** (desde 0.11). `color=(r, g, b)` multiplica los colores de la imagen:
lo blanco toma ese color y lo negro sigue negro. Un cuarto número la hace
transparente. Con una sola imagen blanca tienes luces, gemas o equipos de
todos los colores:

```python
px.graphics.draw(gema, 100, 200, color=(1, 0.3, 0.3))      # roja
px.graphics.draw(nave, 300, 420, color=(1, 1, 1, 0.5))     # a medio desvanecer
```

Multiplicar solo oscurece: para que algo se vea más claro, dibuja la imagen
otra vez con el modo `"add"`.

Si el archivo no existe, el error muestra la ruta pedida y la carpeta del juego.

### Animaciones

Una animación es una **hoja**: una imagen con varios fotogramas. Se recorta
cada fotograma con `new_quad` y se dibuja el que toque:

| Función | Qué hace |
| --- | --- |
| `new_quad(x, y, width, height)` | Recorte de una imagen: un fotograma. |
| `draw(sprite, x, y, quad=..., flip_x=...)` | Dibuja solo ese recorte; con `flip_x=True`, volteado (mirando al otro lado) en el mismo sitio. |

```python
def load():
    global hoja, fotogramas, tiempo
    hoja = px.graphics.new_sprite("assets/hero.png")      # 6 fotogramas de 24×32
    fotogramas = [px.graphics.new_quad(i * 24, 0, 24, 32) for i in range(6)]
    tiempo = 0

def update(dt):
    global tiempo
    tiempo += dt

def draw():
    i = 1 + int(tiempo * 10) % 4          # fotogramas 1 a 4, 10 por segundo
    px.graphics.draw(hoja, x, y, quad=fotogramas[i], flip_x=mirando_izquierda)
```

`int(tiempo * fps) % n` es toda la cuenta de una animación que se repite.

### Partículas

Desde 0.3. Un **sistema de partículas** es un efecto: explosión, polvo,
chispas. Se crea una vez en `load()` con su aspecto, y después se lanza tantas
veces como haga falta:

```python
def load():
    global boom
    boom = px.graphics.new_particle_system(
        colors=[(1, 0.55, 0.1), (1, 0.85, 0.25)],   # naranja y amarillo
        speed=(60, 200),      # píxeles por segundo
        life=(0.4, 0.7),      # segundos
        size=(2, 5),          # lado de cada cuadrado
    )

def explode(x, y):
    boom.emit(30, x, y)       # 30 partículas desde (x, y)

def update(dt):
    boom.update(dt)

def draw():
    px.graphics.draw(boom)
```

| Ajuste | Qué controla |
| --- | --- |
| `colors` | Colores posibles; cada partícula toma uno. |
| `life` | Cuánto dura cada una, en segundos. Se desvanece hasta desaparecer. |
| `speed` | Lo rápido que sale, en píxeles por segundo. |
| `direction` | Hacia dónde, en grados: 0 derecha, 90 abajo, 180 izquierda, 270 arriba. Por defecto, en todas direcciones. |
| `size` | Tamaño en píxeles. |
| `gravity` | Si caen (positivo) o suben (negativo). |
| `limit` | Máximo de partículas vivas (1000). |

Desde 0.15, cinco ajustes más:

| Ajuste | Qué controla |
| --- | --- |
| `end_size` | Tamaño al final de su vida: el humo crece, las chispas encogen. |
| `end_color` | Color al final: el fuego pasa de amarillo a rojo. |
| `spin` | Giro en grados por segundo. Sin él, los cuadrados van derechos. |
| `damping` | Cuánto se frenan: una explosión que sale rápida y se detiene. |
| `rate` | Partículas por segundo que salen solas en cada `update`, desde el punto de `set_position(x, y)`. `set_rate(0)` las para. |

```python
def load():
    global humo
    humo = px.graphics.new_particle_system(
        colors=[(0.8, 0.8, 0.8)], end_color=(0.3, 0.3, 0.3),
        size=3, end_size=10, speed=(10, 30), direction=(250, 290),
        spin=(-90, 90), rate=40,
    )
    humo.set_position(320, 400)   # la chimenea

def update(dt):
    humo.update(dt)               # ya lanza 40 por segundo
```

Cada ajuste admite un número o un par `(mínimo, máximo)`, salvo `end_color`,
`damping` y `rate`. `count()` dice cuántas quedan vivas y `clear()` las quita
todas. Para efectos distintos, crea un sistema para cada uno.

### Canvas: dibujar en una imagen

Desde 0.10. Un canvas es una imagen transparente en la que se dibuja con las
funciones de siempre; después se dibuja en pantalla como un sprite. Sirve para
minimapas, luces, pantalla partida, rastros que no se borran o para dibujar
una sola vez algo grande que no cambia.

| Función | Qué hace |
| --- | --- |
| `new_canvas(width, height)` | Crea un canvas transparente de ese tamaño. Cárgalo en `load()`. |
| `set_canvas(canvas)` | Lo que dibujes después va al canvas. |
| `set_canvas()` | Vuelve a dibujar en la pantalla. |
| `get_canvas()` | Dónde se dibuja: el canvas, o `None` si es la pantalla. |
| `canvas.clear()` | Lo deja transparente; `canvas.clear(r, g, b, a)` lo rellena de un color. |
| `canvas.get_pixel(x, y)`, `sprite.get_pixel(x, y)` | El color `(r, g, b, a)` de un píxel, de 0 a 1. |

```python
def load():
    global minimap
    minimap = px.graphics.new_canvas(160, 90)


def draw():
    px.graphics.set_canvas(minimap)
    minimap.clear(0, 0, 0, 0.6)
    px.graphics.scale(0.25)        # el mundo, a un cuarto
    draw_world()
    px.graphics.origin()
    px.graphics.set_canvas()       # otra vez a la pantalla
    draw_world()
    px.graphics.draw(minimap, 470, 10)
```

**Agujeros:** en un canvas, con `set_blend_mode("replace")` y un color
transparente (`set_color(0, 0, 0, 0)`), lo que dibujes borra. Así se hace un
terreno destructible: el suelo es un canvas y `get_pixel(x, y)[3] > 0` dice
si en ese punto hay suelo. `pypex run examples/terreno` lo enseña.

Cada fotograma empieza dibujando en la pantalla, aunque se te olvide
`set_canvas()`. Con `px.window.set_scale`, el canvas se crea nítido, a la
escala de la ventana.

### Texto

| Función | Qué hace |
| --- | --- |
| `new_font(path=None, size=16)` | Carga una fuente `.ttf`; sin ruta usa la incluida en PyPex (Noto Sans Bold). |
| `set_font(font)` | Fuente que usará `print`. |
| `print(text, x, y)` | Escribe texto (o un número) con la fuente y el color actuales. |
| `font.measure(text)` | Devuelve `(ancho, alto)` del texto en píxeles. |
| `printf(text, x, y, width, align="left")` | Escribe dentro de un ancho: parte las líneas largas y alinea a `"left"`, `"center"` o `"right"` (desde 0.3). |

```python
def load():
    global font
    font = px.graphics.new_font(size=28)
    px.graphics.set_font(font)

def draw():
    px.graphics.printf("VICTORIA", 0, 200, 640, "center")   # centrado en la ventana
    px.graphics.printf("Un mensaje largo se parte en varias líneas.", 20, 300, 150)
```

Antes de 0.3 se centraba midiendo el texto:
`ancho, _ = font.measure(texto)` y `print(texto, (640 - ancho) / 2, 200)`.

### Cámara

Para niveles más grandes que la ventana, se desplaza todo el dibujo:

| Función | Qué hace |
| --- | --- |
| `translate(dx, dy)` | Desplaza todo lo que se dibuje después. |
| `rotate(angle)` | Desde 0.10. Lo gira, en radianes, alrededor del punto (0, 0) actual. |
| `scale(sx, sy=None)` | Desde 0.10. Lo amplía (zoom) o, con menos de 1, lo reduce. |
| `push()` | Guarda la transformación actual. |
| `pop()` | Recupera la última guardada. |
| `origin()` | Quita toda transformación. |
| `inverse_transform_point(x, y)` | Desde 0.10. Qué punto del mundo se ve en `(x, y)` de la pantalla: para saber qué hay bajo el ratón. |
| `transform_point(x, y)` | Desde 0.10. Al revés: dónde se ve en pantalla un punto del mundo. |

```python
def draw():
    px.graphics.push()
    px.graphics.translate(-camera_x, 0)   # el mundo, desplazado
    level.draw(tiles)
    px.graphics.draw(nave, x, y)
    px.graphics.pop()
    px.graphics.print(f"Puntos: {score}", 10, 10)   # el marcador, fijo
```

Para seguir al jugador sin salirse del nivel:

```python
camera_x = min(max(player_x - 640 / 2, 0), level.pixel_width - 640)
```

Cada fotograma empieza sin desplazamiento. `clear()` no se desplaza.

Una cámara con zoom y giro (desde 0.10) mira al punto `(camera_x,
camera_y)` desde el centro de la pantalla:

```python
def draw():
    px.graphics.push()
    px.graphics.translate(320, 180)          # el centro de la pantalla
    px.graphics.scale(zoom)                  # 2 = el doble de cerca
    px.graphics.rotate(-camera_angle)
    px.graphics.translate(-camera_x, -camera_y)
    draw_world()
    px.graphics.pop()
    draw_hud()                               # sin zoom ni giro


def mousepressed(x, y, button):
    # La misma cámara, para saber qué punto del mundo hay bajo el ratón.
    px.graphics.translate(320, 180)
    px.graphics.scale(zoom)
    px.graphics.rotate(-camera_angle)
    px.graphics.translate(-camera_x, -camera_y)
    world_x, world_y = px.graphics.inverse_transform_point(x, y)
    px.graphics.origin()
```

Con zoom, las imágenes se amplían píxel a píxel; con zooms que no son
enteros (1,25) el pixel art puede verse algo irregular.

### Ventana

| Función | Qué hace |
| --- | --- |
| `get_width()`, `get_height()` | Tamaño del juego en píxeles (el de `px.run`; no cambia en pantalla completa). |
| `get_surface()` | Superficie de Pygame de la ventana, para casos avanzados. |

**Uso avanzado:** con `get_surface()` y `import pygame` puedes dibujar lo que
PyPex aún no ofrece, desde `draw()`. No muestres el fotograma, no leas eventos
ni cierres Pygame: eso lo hace PyPex.

```python
import pygame

def draw():
    pygame.draw.circle(px.graphics.get_surface(), (255, 0, 0), (100, 100), 8)
```

## `px.window`

Desde 0.6. Cambia la ventana con el juego en marcha (en `load()` o después).

| Función | Qué hace |
| --- | --- |
| `set_fullscreen(True)` | Pantalla completa; `False` la quita. El juego se amplía al monitor sin deformarse (con franjas negras si hace falta), y el ratón sigue dando las coordenadas del juego. |
| `get_fullscreen()` | `True` si está en pantalla completa. |
| `set_title(texto)`, `get_title()` | Cambia o lee el título de la ventana. |
| `set_size(ancho, alto)` | Cambia el tamaño del juego. |
| `set_icon(ruta)` | Desde 0.7. Icono de la ventana y de la barra de tareas, desde una imagen del juego (un PNG de 32×32 o 64×64). |
| `get_desktop_size()` | Desde 0.7. Ancho y alto de la pantalla, para elegir un tamaño que quepa. Con varios monitores, el primero. |
| `set_scale(n)` | Desde 0.8. Ventana `n` veces más grande, nítida, sin cambiar las coordenadas del juego. Si no cabe en la pantalla, usa la mayor escala que quepa. |
| `get_scale()` | Desde 0.8. La escala que se usa de verdad (1 si no se pidió otra). |

```python
def keypressed(key):
    if key == "f11":
        px.window.set_fullscreen(not px.window.get_fullscreen())
```

### Una ventana más grande y nítida

Un juego de 640×480 se ve pequeño en una pantalla grande. Con
`set_scale(2)` en `load()` la ventana mide 1280×960, pero el juego sigue
siendo de 640×480: las posiciones, `get_width()`, la cámara y el ratón no
cambian. El texto y las formas se dibujan a la resolución de la ventana, así
que se ven nítidos, y las imágenes se amplían sin suavizar, con el píxel
limpio:

```python
def load():
    px.window.set_scale(2)
```

Si la pantalla es pequeña (un portátil de 1366×768), PyPex usa la mayor
escala que quepa; `get_scale()` dice cuál. Los juegos de ejemplo Invasores,
Brinco y Fortín lo usan desde 0.8.

## `px.timer`

Desde 0.6. El tiempo del juego, con el juego en marcha.

| Función | Qué hace |
| --- | --- |
| `get_time()` | Segundos desde que empezó el juego. |
| `get_delta()` | El `dt` del fotograma actual, el mismo que recibe `update`. |
| `get_fps()` | Fotogramas por segundo. |

```python
def draw():
    px.graphics.print(f"FPS: {px.timer.get_fps()}", 10, 10)
    if int(px.timer.get_time() * 2) % 2 == 0:  # parpadea
        px.graphics.print("Pulsa Espacio", 260, 300)
```

## `px.save`

Desde 0.7. Guarda datos que duran entre partidas: el récord, las opciones, la
partida. Con el juego en marcha.

| Función | Qué hace |
| --- | --- |
| `write(name, data)` | Guarda `data` con el nombre `name`. Vale lo que admite JSON: números, textos, `True`, `False`, `None`, listas y diccionarios con claves de texto. |
| `read(name, default=None)` | Lo guardado en `name`, o `default` si todavía no hay nada. |
| `exists(name)` | `True` si hay algo guardado con ese nombre. |
| `remove(name)` | Lo borra; `True` si existía. |
| `get_folder()` | La carpeta donde se guarda, para decírsela a quien juega. |

```python
record = 0

def load():
    global record
    record = px.save.read("record", 0)

def quit():
    px.save.write("record", record)
```

`name` es un nombre simple, como `"record"` o `"partida1"`, sin carpetas. Tampoco vale un nombre que Windows reserva, como `aux` o `con`.
Cada juego guarda en su propia carpeta, con el título de `px.run`: en Linux,
`~/.local/share/<título>/`; en Windows, `%APPDATA%\<título>\`. Si cambias el
título, el juego empieza sin lo guardado. Cada guardado se escribe completo o
no se escribe: si el juego se cierra a medias, queda el anterior.

Con `pypex run --headless` se guarda en una carpeta temporal que se borra al
terminar, para que las pruebas no toquen tus partidas. La variable de entorno
`PYPEX_SAVE_DIR` elige otra carpeta.

## `px.gamepad`

Desde 0.7. Mandos de Xbox, PlayStation y la mayoría de mandos USB o Bluetooth.
Los botones tienen el mismo nombre en todos: `"a"` es siempre el de abajo de
los cuatro de la derecha (la A de Xbox, la X de PlayStation).

| Función | Qué hace |
| --- | --- |
| `is_down(button, gamepad=1)` | `True` si el botón está pulsado. `False` si ese mando no está conectado. |
| `get_axis(axis, gamepad=1)` | Posición de una palanca, de -1 a 1 (izquierda y arriba son negativos), o de un gatillo, de 0 a 1. Por debajo de 0,15 vale 0, para que el personaje no se mueva solo. |
| `get_count()` | Cuántos mandos hay conectados. |
| `vibrate(strength, duration, gamepad=1)` | Desde 0.10. Hace vibrar el mando con fuerza de 0 a 1 durante unos segundos: `px.gamepad.vibrate(0.6, 0.2)` para un golpe. Devuelve `False` si el mando no está conectado o no vibra; el juego no tiene que comprobarlo. Con fuerza 0 se para. |

Botones: `"a"`, `"b"`, `"x"`, `"y"`, `"start"`, `"back"`, `"leftshoulder"`,
`"rightshoulder"`, `"leftstick"`, `"rightstick"` (pulsar la palanca),
`"dpup"`, `"dpdown"`, `"dpleft"`, `"dpright"` (la cruceta). Ejes: `"leftx"`,
`"lefty"`, `"rightx"`, `"righty"`, `"triggerleft"`, `"triggerright"`.

Los mandos se numeran desde 1 en el orden en que se conectan. Para avisos al
pulsar, escribe [`gamepadpressed`](#funciones-que-escribes-tú).

Para comprobar un mando, `pypex run examples/mandos` muestra lo que PyPex
recibe de cada botón, palanca y gatillo.

```python
def update(dt):
    global x
    x += px.gamepad.get_axis("leftx") * 200 * dt
    if px.keyboard.is_down("right") or px.gamepad.is_down("dpright"):
        x += 200 * dt

def gamepadpressed(gamepad, button):
    if button == "a":
        saltar()
```

## `px.system`

Desde 0.7.

| Función | Qué hace |
| --- | --- |
| `get_os()` | `"linux"`, `"windows"` o `"macos"`. |
| `open_url(url)` | Abre una dirección `http://` o `https://` en el navegador. Con `pypex run --headless` no abre nada. |
| `set_clipboard_text(text)` | Desde 0.10. Copia el texto al portapapeles, para pegarlo en otro programa. |
| `get_clipboard_text()` | Desde 0.10. El texto copiado; `""` si no hay. |

```python
def keypressed(key):
    if key == "i":
        px.system.open_url("https://tu-usuario.itch.io/tu-juego")
    elif key == "c":
        px.system.set_clipboard_text(f"cueva-{seed}")   # para compartir el mapa
```

## `px.math`

Desde 0.10. `px.math.noise(x, y=None, z=None)` da un número de 0 a 1 que
cambia **poco a poco**: dos puntos cercanos dan valores parecidos, y el
mismo punto da siempre lo mismo. Sirve para cuevas, montañas, nubes o un
temblor suave, que con `random` saldrían a saltos.

```python
for row in range(rows):
    for column in range(columns):
        if px.math.noise(column * 0.05, row * 0.05) > 0.55:
            walls.add((column, row))           # roca
```

- **Tamaño de las formas:** multiplica las coordenadas por un número
  pequeño (`0.02`) para formas grandes y suaves, y por uno mayor (`0.3`)
  para detalle. Sumar dos capas, una grande y otra pequeña, da bordes
  más naturales.
- **Otro mundo:** suma un número a las coordenadas
  (`noise(x * 0.05 + seed, y * 0.05)`): no hay semilla.
- **Algo que se mueve:** usa el tiempo como tercera coordenada,
  `noise(x * 0.05, y * 0.05, px.timer.get_time() * 0.5)`.
- Cada llamada tarda unos microsegundos: para un mapa grande, calcúlalo
  una vez en `load()` (y dibújalo en un [canvas](#canvas-dibujar-en-una-imagen)).

Para lo demás, el `math` y el `random` de Python.

## `px.physics`

Desde 0.11, con `pip install "pypex-engine[physics]"`. Cuerpos que caen,
ruedan, rebotan y se apilan. La guía [Física](fisica.md) lo explica paso a
paso; esto es el resumen.

```python
def load():
    global world, box
    world = px.physics.new_world(gravity_y=900)
    px.physics.new_edge(world, 0, 440, 640, 440)          # suelo
    box = px.physics.new_body(world, 320, 50)
    px.physics.new_rectangle(box, 40, 30, data="caja")

def update(dt):
    world.update(dt)

def draw():
    px.physics.debug_draw(world)
```

| Función | Qué hace |
| --- | --- |
| `new_world(gravity_x=0, gravity_y=0)` | Un mundo; la gravedad, en píxeles por segundo². |
| `new_body(world, x, y, kind="dynamic")` | Un cuerpo: `"dynamic"`, `"static"` o `"kinematic"`. |
| `new_circle(body, radius)` | Forma de círculo. |
| `new_rectangle(body, width, height)` | Forma de rectángulo, centrada. |
| `new_polygon(body, vertices)` | Forma de polígono convexo, medida desde el cuerpo. |
| `new_edge(world, x1, y1, x2, y2)` | Suelo, pared o rampa. |
| `new_revolute_joint(a, b, x, y)` | Bisagra; `a` puede ser el mundo. |
| `new_rope_joint(a, b, x1, y1, x2, y2, length)` | Cuerda de longitud máxima `length`. |
| `new_spring_joint(a, b, x1, y1, x2, y2, length=, frequency=, damping=)` | Muelle (desde 0.12). |
| `debug_draw(world)` | Dibuja las formas que chocan. |

Las formas aceptan `density` (menos `new_edge`), `friction`, `restitution`,
`sensor`, `data` y, desde 0.13, `group`: las formas del mismo grupo no chocan
entre sí.

| Mundo | Qué hace |
| --- | --- |
| `update(dt)` | Avanza la simulación. |
| `set_callbacks(begin=None, end=None)` | Llama a `begin(a, b)` y `end(a, b)` cuando dos formas se tocan y se separan. |
| `raycast(x1, y1, x2, y2, *, ignore_group=None)` | Lo primero que toca la línea: `(forma, x, y, nx, ny)` o `None`. Desde 0.13, `ignore_group` omite las formas de ese grupo. |
| `query_point(x, y)` | Las formas bajo un punto. |
| `get_bodies()`, `get_space()` | Los cuerpos; el espacio de pymunk. |

| Cuerpo | Qué hace |
| --- | --- |
| `get_position()`, `set_position(x, y)` | Dónde está. |
| `get_angle()`, `set_angle(angle)` | Giro en radianes. |
| `get_velocity()`, `set_velocity(vx, vy)` | Píxeles por segundo. |
| `get_angular_velocity()`, `set_angular_velocity(speed)` | Radianes por segundo. |
| `apply_impulse(ix, iy, x=None, y=None)` | Un golpe, en el centro o en un punto. |
| `apply_force(fx, fy)` | Empuje continuo: en cada `update`. |
| `get_mass()` | Su masa, para calcular golpes. |
| `destroy()`, `is_destroyed()` | Lo quita del mundo. |
| `get_body()` | El cuerpo de pymunk. |

De una forma, `shape.get_body()` da su cuerpo y `shape.data`, lo que guardaste.
Una unión se suelta con `joint.destroy()`. Desde 0.12, una bisagra puede tener
motor: `joint.set_motor(speed, torque)`; ver [Muelles y motores](fisica.md#muelles-y-motores).

## `px.audio`

Efectos de sonido y música. Se cargan en `load()`, con rutas relativas a
la carpeta del juego. Formatos: WAV y OGG.

| Función | Qué hace |
| --- | --- |
| `new_source(path)` | Carga un sonido y lo devuelve. |
| `set_volume(v)`, `get_volume()` | Volumen general, de 0 a 1. |
| `stop()` | Detiene todos los sonidos. |
| `is_available()` | `True` si el equipo tiene salida de audio. |

Cada sonido tiene:

| Método | Qué hace |
| --- | --- |
| `play()` | Lo reproduce desde el principio (si ya sonaba, vuelve a empezar; si estaba en pausa, sigue). |
| `stop()`, `pause()` | Lo detiene o lo pausa. |
| `is_playing()` | `True` mientras suena. |
| `set_looping(True)` | Repetir sin fin, para música de fondo. |
| `set_volume(v)`, `get_volume()` | Su volumen, de 0 a 1. |
| `get_duration()` | Duración en segundos. |
| `set_pan(pan)`, `get_pan()` | Desde 0.10. De dónde viene: -1 izquierda, 0 centro, 1 derecha. |
| `set_pitch(pitch)`, `get_pitch()` | Desde 0.10. Tono: 1 normal, 2 más agudo (y más corto), 0,5 más grave (y más largo). De 0,25 a 4. Desde 0.13, en un bucle cambia mientras suena. |

**Música larga:** desde 0.10, `new_source(path, "stream")` no carga la
canción entera en memoria: la va leyendo mientras suena. Solo suena una
música `"stream"` a la vez; las fuentes `"stream"` no admiten `set_pan` ni
`set_pitch`.

**Un motor que sube de vueltas** (desde 0.13): en un sonido en bucle,
`set_pitch` cambia el tono mientras suena, y se puede llamar en cada
fotograma.

```python
def load():
    global motor
    motor = px.audio.new_source("sounds/motor.wav")
    motor.set_looping(True)
    motor.set_pitch(0.8)
    motor.play()


def update(dt):
    motor.set_pitch(0.8 + velocidad / 500)
```

**Que un golpe no suene siempre igual:** prepara en `load()` dos o tres
copias con tonos distintos y elige una al azar. `set_pitch` tarda unos
milisegundos en un sonido suelto (prepara una copia): no la llames en cada
fotograma.

```python
def load():
    global golpes
    golpes = []
    for tono in (0.9, 1.0, 1.12):
        golpe = px.audio.new_source("sounds/hit.wav")
        golpe.set_pitch(tono)
        golpes.append(golpe)


def golpear(x):
    golpe = random.choice(golpes)
    golpe.set_pan(x / 640 * 2 - 1)   # suena del lado de la pantalla donde ocurre
    golpe.play()
```

```python
def load():
    global disparo, musica
    disparo = px.audio.new_source("sounds/shoot.wav")
    musica = px.audio.new_source("sounds/musica.ogg", "stream")
    musica.set_looping(True)
    musica.play()

def keypressed(key):
    if key == "space":
        disparo.play()
```

Si el ordenador no tiene salida de audio, todo sigue funcionando en silencio.
Un mismo sonido no se superpone consigo mismo: para eso, carga varias copias.

## `px.tilemap`

Un nivel se escribe como texto, un carácter por casilla:

```text
..........
..P....o..
##########
```

| Función | Qué hace |
| --- | --- |
| `load(path, tile_size=32)` | Lee el nivel desde un archivo (en `load()`). |
| `from_text(text, tile_size=32)` | Lo crea desde un texto del propio programa. |

El mapa que devuelven tiene:

| Miembro | Qué hace |
| --- | --- |
| `width`, `height` | Columnas y filas. |
| `get(col, row)` | Qué carácter hay en una casilla (fuera del mapa, `"."`). |
| `set(col, row, char)` | Cambia una casilla, por ejemplo al recoger una moneda. |
| `find(char)` | Lista de casillas `(col, row)` con ese carácter. |
| `cell_at(x, y)` | En qué casilla está un píxel. |
| `cell_rect(col, row)` | El `Rect` de una casilla, para choques. |
| `cells_in(rect)` | Casillas que toca un `Rect`. |
| `move(rect, dx, dy, solid="#")` | Mueve un `Rect` sin atravesar los caracteres de `solid`; devuelve por qué lados chocó. |
| `find_path(start, goal, solid="#")` | Camino más corto entre dos casillas, o `None` si no hay (desde 0.3). |
| `draw(images)` | Dibuja el mapa; `images` dice qué imagen lleva cada carácter. |

`col` y `row` son siempre enteros: para pasar de píxeles a casilla usa
`cell_at(x, y)`. Desde 0.14, `get(1.5, 0)` o `get(True, 0)` dan `TypeError`.

```python
def load():
    global level, tiles
    level = px.tilemap.load("levels/1.txt")
    tiles = {"#": px.graphics.new_sprite("assets/grass.png")}
    col, row = level.find("P")[0]           # dónde empieza el jugador

def draw():
    level.draw(tiles)                       # "." no tiene imagen: no se dibuja
```

### Moverse sin atravesar el escenario

`move` cambia el `Rect` y devuelve un resultado con `left`, `right`, `top` y
`bottom` (suelo). Con él se hace la gravedad y el salto:

```python
def update(dt):
    global vy, on_ground
    vy = min(vy + 1500 * dt, 600)                 # gravedad, con caída máxima
    hit = level.move(box, vx * dt, vy * dt, solid="#B")
    if hit.bottom or hit.top:
        vy = 0                                    # suelo o techo: se para
    on_ground = hit.bottom                        # solo se salta si es True

def keypressed(key):
    global vy
    if key == "space" and on_ground:
        vy = -520
```

Avanza en pasos de medio mosaico, así que no atraviesa nada aunque el juego
vaya lento. Fuera del mapa no hay nada sólido: si el jugador cae por un
hueco, lo detecta el juego con `box.top > level.pixel_height`.

### Buscar un camino

Desde 0.3. `find_path` da la lista de casillas que hay que recorrer, de la
salida a la meta, moviéndose en horizontal y vertical:

```python
start, goal = level.find("S")[0], level.find("C")[0]
route = level.find_path(start, goal, solid="#T")
if route is None:
    print("No hay camino")
else:
    col, row = route[1]          # la siguiente casilla a la que ir
```

Para mover algo por el camino, ve de centro en centro de casilla
(`level.cell_rect(col, row)` da su `Rect`). Si el mapa cambia, por ejemplo al
poner un obstáculo, vuelve a pedir el camino. Para comprobar si un obstáculo
cerraría el paso, ponlo con `set`, busca y, si da `None`, quítalo.

Qué significa cada carácter lo decides tú: el mapa solo guarda letras.
Si cambias muchas casillas a la vez según sus vecinas, decide primero todas y
cámbialas después; si no, una casilla ya cambiada confunde a la siguiente.
Y si cambias una casilla sólida por otro carácter (por ejemplo `#` por `d`
para dibujar tierra), añade el nuevo a `solid` en `move`: si no, se podrá
atravesar.

## `px.Rect`

```python
px.Rect(x, y, width, height)
```

Rectángulo para detectar choques. Tiene `x`, `y`, `width`, `height`, los bordes
`left`, `top`, `right`, `bottom` y estos métodos:

| Método | Qué hace |
| --- | --- |
| `overlaps(otro)` | `True` si los dos rectángulos se solapan. Tocarse solo por el borde no cuenta. |
| `contains(x, y)` | `True` si el punto está dentro; por ejemplo, el puntero sobre un botón (desde 0.3). |
| `copy()` | Copia independiente. |
| `as_tuple()` | `(x, y, width, height)`. |

```python
from pypex import Rect

bala = Rect(bullet["x"], bullet["y"], 4, 12)
enemigo = Rect(enemy["x"] + 2, enemy["y"] + 3, 20, 18)
if bala.overlaps(enemigo):
    print("¡Impacto!")
```

## `px.scene`

Desde 0.5. Para repartir un juego con varias pantallas en un archivo por
pantalla. Es opcional. La [guía de escenas](tutorial/escenas.md) lo explica
paso a paso.

Una **escena** es un archivo con las funciones de siempre (`update`, `draw`,
`keypressed`…). También puede ser un diccionario de funciones o un objeto.
Además puede tener estas:

| Función de la escena | Cuándo la llama PyPex |
| --- | --- |
| `enter(...)` | Cada vez que se pone arriba; recibe lo que pasaste a `switch` o `push`. |
| `leave()` | Cuando se quita. |
| `pause()` | Cuando otra escena se pone encima. |
| `resume()` | Cuando vuelve a quedar arriba. |

`textinput`, `wheelmoved` y `quit` (desde 0.6) también llegan a la escena de
arriba.

| Función | Qué hace |
| --- | --- |
| `px.scene.switch(escena, ...)` | Cambia a esa escena; las demás se quitan. |
| `px.scene.push(escena, ...)` | La pone encima de la actual, que se congela (pero se sigue viendo). |
| `px.scene.pop()` | Quita la de arriba; la de debajo sigue donde estaba. |
| `px.scene.current()` | La escena de arriba, o `None`. |

Solo la escena de arriba recibe `update` y el teclado y el ratón; todas se
dibujan, de abajo arriba.

```python
# main.py
import pypex as px
import titulo

def load():
    px.scene.switch(titulo)

px.run("Mi juego", 640, 480)

# titulo.py
import pypex as px
import juego

def keypressed(key):
    if key == "return":
        px.scene.switch(juego, segundos=20)   # juego.enter(segundos=20)

# juego.py
import pypex as px
import pausa

def enter(segundos):
    global time_left
    time_left = segundos

def keypressed(key):
    if key == "escape":
        px.scene.push(pausa)      # pausa.py llama a px.scene.pop() para volver
```

Para compartir datos entre escenas, un archivo propio (`estado.py`) que todas
usan con `import estado` y `estado.record`.

## Receta: un botón

PyPex no trae botones: se hacen con un `Rect`, el ratón y
`printf`. El botón actúa al **soltar** dentro de él, como en casi todos los
programas, para que se pueda cancelar arrastrando fuera:

```python
def load():
    global play_button, pressed
    play_button = px.Rect(240, 250, 160, 44)
    pressed = False

def mousepressed(x, y, button):
    global pressed
    pressed = button == 1 and play_button.contains(x, y)

def mousereleased(x, y, button):
    global pressed
    if pressed and play_button.contains(x, y):
        start_game()
    pressed = False

def draw():
    b = play_button
    if b.contains(*px.mouse.get_position()):   # el puntero está encima
        px.graphics.set_color(0.4, 0.45, 0.6)
    else:
        px.graphics.set_color(0.28, 0.3, 0.4)
    px.graphics.rectangle("fill", b.x, b.y, b.width, b.height)
    px.graphics.set_color(1, 1, 1)
    px.graphics.printf("Jugar", b.x, b.y + 12, b.width, "center")
```

Con varios botones, guárdalos en una lista de diccionarios con su `Rect`, su
texto y la función que llaman, como hace `games/defense/main.py`.

## El comando `pypex`

Desde 0.4. Con el entorno virtual activado, el comando `pypex` está disponible
en la terminal. Si no se encuentra (pasa a veces en Windows), escribe
`python -m pypex` en su lugar: hace lo mismo.

### `pypex new carpeta`

Crea un juego mínimo que ya funciona: `main.py`, `README.md`,
`assets/player.png` y, desde 0.14, `AGENTS.md`, con instrucciones para un
agente de IA. No toca una carpeta que ya tenga archivos.

```bash
pypex new mi_juego
pypex run mi_juego
```

### `pypex run`

Ejecuta el `main.py` de una carpeta (por defecto, la actual) o el archivo que
indiques, igual que `python main.py`.

```bash
pypex run                 # main.py de la carpeta actual
pypex run mi_juego        # main.py de mi_juego
pypex run paso3.py        # un archivo concreto
```

| Opción | Para qué |
| --- | --- |
| `--watch` | Reinicia el juego cada vez que guardas un archivo de la carpeta (código, imágenes, sonidos, mapas). Si el juego falla, espera a que lo arregles. Ctrl+C para salir. |
| `--stats` | Muestra arriba a la izquierda los FPS, los milisegundos de `update` y `draw` y el peor fotograma del último segundo. |
| `--profile` | Al cerrar, lista las funciones de tu juego que más tiempo usaron. |
| `--frames N` | Cierra el juego tras `N` fotogramas. |
| `--headless` | Sin ventana ni sonido y con `dt` fijo de 1/60 s; para pruebas y agentes. |
| `--screenshot archivo.png` | Guarda el último fotograma al terminar. |
| `--seed N` | Fija el azar: con `--headless`, la misma semilla da siempre la misma partida. |
| `--press tecla@N[+M]` | Desde 0.14. Pulsa una tecla en el fotograma `N` y la suelta `M` fotogramas después (1 si no pones `+M`). Repítela para varias teclas. |

```bash
# Una captura de Fortín sin abrir ventana:
pypex run games/defense --headless --frames 120 --screenshot fortin.png
# Mantiene la derecha 2 segundos y salta en el fotograma 30:
pypex run mi_juego --headless --frames 150 --press right@1+120 --press space@30 --screenshot fin.png
# ¿Qué parte de mi juego es lenta?
pypex run mi_juego --profile
```

`--stats` muestra una línea como esta:

```text
60 FPS · update 1.2 ms · draw 3.4 ms · peor 6.1 ms
```

Un fotograma dura 16,7 ms a 60 FPS: si `update` más `draw` se acercan a esa
cifra, el juego empezará a ir a saltos. `--profile` dice qué función tuya tiene
la culpa:

```text
Funciones de tu juego que más tiempo usaron (total incluye lo que llaman):
   llamadas   propio ms    total ms  función
        400         3.4      2386.8  main.py:538 draw
        400         1.4      2062.6  main.py:558 draw_map
```

### `pypex doctor`

Revisa la instalación y, si le das una carpeta, tu proyecto: que `main.py`
llama a `px.run()`, que las funciones tienen el nombre y los parámetros que
PyPex espera, que existen las imágenes, sonidos y mapas que pides y que el
juego arranca. Cada problema dice dónde está y cómo arreglarlo.

```bash
pypex doctor              # solo la instalación
pypex doctor mi_juego     # la instalación y el proyecto
```

```text
Proyecto mi_juego
  [ok] mi_juego/main.py llama a px.run() en la línea 50.
  [error] mi_juego/main.py, línea 17: no existe la imagen 'assets/playr.png' en mi_juego. ¿Quisiste decir 'assets/player.png'?
  [omitido] Prueba de arranque: corrige antes los errores de arriba.
```

Termina con código 1 si hay errores y 0 si no, para usarlo en integración
continua.

### `pypex export`

Desde 0.6. Convierte tu juego en una carpeta que cualquiera puede abrir **sin
instalar Python**, y en un `.zip` listo para compartir o subir a itch.io.
Necesita PyInstaller, que se instala aparte:

```bash
pip install "pypex-engine[export]"
pypex export mi_juego
```

```text
Listo. En mi_juego/exportado:
  Mi juego-linux/      la carpeta del juego, con LICENCIAS/ y AVISOS.txt
  Mi juego-linux.zip   para compartir o subir a itch.io
```

| Opción | Qué hace |
| --- | --- |
| `--name NOMBRE` | Nombre del ejecutable. Por defecto, el título de `px.run("…")`. |
| `--output CARPETA` | Dónde dejarlo. Por defecto, `exportado` dentro del juego. |
| `--console` | En Windows, muestra la consola para ver los errores. |

- Exporta para el sistema en el que lo ejecutas: en Linux, un juego para
  Linux; en Windows, para Windows.
- Antes revisa el proyecto como `pypex doctor` y no exporta si hay errores.
- Copia todos los archivos del juego (imágenes, sonidos, mapas) en su sitio,
  así que las rutas como `"assets/nave.png"` siguen funcionando. Lo que no
  quieras repartir (fuentes de arte, bocetos) ponlo en una carpeta cuyo nombre
  empiece por punto, como `.fuentes/`: las ocultas no se copian.
- Puedes usar la biblioteca estándar de Python, también `uuid`, `ctypes`,
  `sqlite3` y `decimal` (en Linux, desde 0.11). La excepción es
  `readline`, que no se incluye: es GPL y solo sirve en la terminal.
- Añade `LICENCIAS/` y `AVISOS.txt` con las licencias de PyPex, Python,
  pygame-ce y sus bibliotecas: no tienes que hacer nada más para cumplirlas.
  Si tu carpeta tiene un archivo `LICENSE`, también lo copia.
- Reparte la carpeta entera (o el `.zip`): el ejecutable no funciona solo.

Paso a paso hasta una página de itch.io: [Publica tu juego](publica-tu-juego.md).

### `pypex mcp`

Desde 0.14. Abre un servidor para que un agente de IA consulte la API, cree,
revise y ejecute juegos y vea una captura. No lo abres tú: lo abre el agente.

```bash
claude mcp add pypex -- pypex mcp    # por ejemplo, en Claude Code
```

Cómo conectarlo a otros agentes y qué puede tocar, en [PyPex y la IA](ia.md).

### `pypex version`

Una línea con las versiones de PyPex, pygame-ce, SDL y Python. Cópiala al pedir
ayuda.

## Errores frecuentes

Desde 0.4 los errores señalan, al final de la traza, la línea de tu juego que
los provocó (`En tu juego: main.py, línea 17, en load()`), y `pypex doctor
mi_juego` encuentra muchos de ellos antes de ejecutar.

| Mensaje | Causa |
| --- | --- |
| `ModuleNotFoundError: No module named 'pypex'` | El entorno `.venv` no está activado: `source .venv/bin/activate`. |
| `px.graphics solo funciona con el juego en marcha` | Se cargó o dibujó fuera de `load()`/`draw()`, por ejemplo al importar el archivo. |
| `No se encontró la imagen ...` / `el sonido ...` / `el mapa ...` | La ruta no existe dentro de la carpeta del juego; el mensaje muestra dónde se buscó y, desde 0.4, `¿Quisiste decir ...?` si hay un archivo parecido. |
| `PyPex: aviso: ... la función updte se parece a update` | Una función tiene el nombre mal escrito y PyPex no la llamará. Corrige el nombre. |
| `update debe recibir dt (escribe def update(dt):)` | A una función le faltan o le sobran parámetros. El mensaje dice cómo escribirla y dónde está. |
| `px.scene.pop() necesita una escena debajo` | Se llamó a `pop` sin un `push` antes; para cambiar de pantalla, usa `switch`. |
| `se recibió la clase ... Pasa un objeto` | A `switch` y `push` se les pasa un objeto (`Pausa()`), no la clase. |
| `... terminó sin llamar a px.run()` | Falta `px.run("Mi juego", 640, 480)` al final de `main.py`. |
| `El recorte ... se sale de la imagen` | Un `new_quad` pide una zona más grande que la hoja: revisa ancho, alto y número de fotogramas. |
| `pop() sin un push() antes` | Hay más `pop()` que `push()` en el fotograma. |
| `Todas las filas del mapa ... deben medir lo mismo` | Una línea del nivel es más corta o más larga; el mensaje dice cuál. |
| `Tecla desconocida: ...` | El nombre no está en la lista de teclas de arriba. |
| `El canal 'r' vale 255; los colores usan el rango 0.0–1.0` | Los colores van de 0 a 1: divide entre 255. |
