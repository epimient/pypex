# Contrato de la API de PyPex

**Estado:** contrato vigente de 0.1 a 0.13 en un solo documento (D-029). Sustituye al contrato de clases (`Game`, `Scene`, `Entity`, `Input`) por decisión D-022 del 12 de diciembre de 2026. Validado por pruebas sin pantalla en Linux; falta jugar a mano en un Windows real (P10-08). Un cambio de firma debe registrarse en `decisiones/README.md` y reflejarse en ejemplos y pruebas.

**Versiones:** lo que no lleva marca existe desde 0.1. Lo añadido después se marca con «desde 0.2» y la decisión que lo aprobó. Hasta 0.1 este documento se llamó `contratos-api-0.1.md`.

## Idea

En PyPex el juego escribe funciones normales y llama a `px.run()`. No hay que heredar de ninguna clase ni registrar nada.

```python
import pypex as px

def load():
    global nave, x
    nave = px.graphics.new_sprite("assets/player.png")
    x = 300

def update(dt):
    global x
    if px.keyboard.is_down("left", "a"):
        x -= 220 * dt

def keypressed(key):
    if key == "escape":
        px.quit()

def draw():
    px.graphics.draw(nave, x, 424)

px.run("Mi juego", 640, 480)
```

## Reglas comunes

- Posiciones y tamaños en píxeles, origen `(0, 0)` arriba a la izquierda, `y` positivo hacia abajo. Se aceptan decimales; se redondean al dibujar.
- `dt` son los segundos desde el fotograma anterior. El bucle apunta a 60 FPS y limita `dt` a `0.1` s (`clamp_dt`, D-013).
- Hay una sola ventana por proceso. `px.graphics` y `px.keyboard` son módulos con estado propio.
- Los colores van de `0.0` a `1.0`.
- Errores de los argumentos (regla fijada en D-063, desde 0.9): un argumento del tipo equivocado produce `TypeError` (un número donde va texto, un decimal donde va un entero, un texto donde va `True`/`False`); uno del tipo correcto pero fuera de rango o desconocido, `ValueError` (`set_scale(0)`, `rectangle("relleno", …)`); un archivo que falta, `FileNotFoundError`; una función que necesita la ventana llamada fuera de `px.run`, `RuntimeError`.
- Una excepción del juego se propaga con su traceback; el motor cierra Pygame antes. Desde 0.4 (D-037) los mensajes señalan el archivo y la línea del juego (ver «Mensajes de error»).

## Funciones que escribe el juego

Todas son opcionales. `px.run()` las busca por nombre.

| Función | Cuándo se llama |
| --- | --- |
| `load()` | Una vez, con la ventana ya abierta. Aquí se cargan imágenes y fuentes. |
| `update(dt)` | Cada fotograma, después de los avisos de teclado. |
| `draw()` | Cada fotograma, después de `update`, con la pantalla ya limpia. |
| `keypressed(key)` | Al pulsar una tecla; `key` es su nombre (`"space"`, `"a"`, `"return"`, `"f1"`). |
| `keyreleased(key)` | Al soltarla. |
| `actionpressed(action)`, `actionreleased(action)` | Desde 0.13 (D-079). Al activar o soltar una acción de `px.input`, una vez aunque tenga varios controles. Al cruzar una palanca de lado se avisa primero de la acción soltada. Llegan también a la escena activa. |
| `mousepressed(x, y, button)` | Desde 0.3 (D-032). Al pulsar un botón del ratón; `(x, y)` en píxeles de la ventana y `button` como en `px.mouse`. |
| `mousereleased(x, y, button)` | Desde 0.3. Al soltarlo. Una suelta sin pulsación previa en la ventana no se avisa. |
| `mousemoved(x, y, dx, dy)` | Desde 0.10 (D-070). Al mover el ratón: `(x, y)` enteros como `get_position()` y `(dx, dy)` el movimiento desde el aviso anterior, en píxeles del juego (divididos por la escala de `px.window.set_scale`, así que pueden tener decimales). En modo relativo, `dx` y `dy` siguen llegando aunque el puntero no se mueva por la pantalla. |
| `textinput(text)` | Desde 0.6 (D-053). Texto escrito, ya compuesto por el sistema (mayúsculas, acentos, `ñ`): sirve para escribir un nombre. Llega además de `keypressed`, que sigue avisando de cada tecla. |
| `wheelmoved(x, y)` | Desde 0.6 (D-053). La rueda del ratón: `y` positivo hacia arriba, `x` positivo hacia la derecha. |
| `quit()` | Desde 0.6 (D-053). Al pedir cerrar, con la ventana o con `px.quit()`. Si devuelve `True`, el juego no se cierra (sirve para preguntar «¿Seguro?»); cualquier otro valor deja cerrar. Sirve también para guardar la partida. No se llama si el juego termina por un error ni al agotarse `pypex run --frames`. |

Orden de un fotograma: eventos → avisos de teclado, texto y ratón en el orden en que llegaron → `update(dt)` → limpieza con el color de fondo → `draw()` → presentación. El juego nunca presenta el fotograma ni lee la cola de eventos.

## `px.run` y `px.quit`

| Miembro | Contrato |
| --- | --- |
| `px.run(title="PyPex", width=800, height=600, *, game=None, root=None)` | Abre la ventana, llama a `load()` y repite el fotograma hasta que se cierre. Bloquea hasta terminar y siempre cierra Pygame. Sin `game`, busca las funciones en el archivo que llama a `run`. `game` acepta un módulo, un diccionario o un objeto (también una instancia con métodos). Los recursos se buscan en `root`; si no se da, en la carpeta del archivo del juego (de una instancia, el archivo de su clase, desde 0.13.1) o, si no hay archivo, en la actual. Puede llamarse de nuevo al terminar, pero no dentro de otro `run` (`RuntimeError`). `width` y `height` deben ser enteros positivos; un nombre de función que no sea invocable produce `TypeError`. |
| `px.quit()` | Cierra el juego al terminar el fotograma actual. Cerrar la ventana tiene el mismo efecto, pero sin ejecutar ese fotograma. Desde 0.6, antes de cerrar se llama a `quit()` del juego y de la escena de arriba; si alguna devuelve `True`, el juego sigue. |

**Carpeta del juego:** las rutas relativas de recursos se resuelven desde la carpeta del archivo que define las funciones (su `__file__`), con respaldo al directorio actual. `root=` la fija de forma explícita (D-016). Así `python games/invaders/main.py` funciona desde cualquier directorio.

## `px.keyboard`

| Miembro | Contrato |
| --- | --- |
| `px.keyboard.is_down(*keys)` | `True` si alguna de las teclas nombradas está pulsada. Acepta varias para dar controles alternativos: `is_down("left", "a")`. Sin teclas produce `TypeError`; un nombre desconocido, `ValueError`. |
| `px.keyboard.set_key_repeat(enabled)`, `has_key_repeat()` | Desde 0.15 (D-084). Con `True`, una tecla mantenida vuelve a llamar a `keypressed` a los 0,4 s y después cada 40 ms; `keyreleased` llega una vez al soltarla. `actionpressed` no se repite. Un valor que no es `bool` → `TypeError`. Cada `run` empieza sin repetición. |

Nombres válidos: letras, dígitos, `f1`–`f12`, flechas (`left`, `right`, `up`, `down`), `space`, `return` (o `enter`), `escape` (o `esc`), `tab`, `backspace`, modificadores (`shift`, `ctrl`, `alt` y sus variantes `l`/`r`) y signos de puntuación comunes. `keypressed` recibe el nombre principal (`"return"`, `"escape"`, `"shift"`). Si la ventana pierde el foco, el motor suelta todas las teclas y llama a `keyreleased` por cada una, para que ninguna quede pulsada. Para pulsaciones únicas, como disparar una vez o empezar la partida, se usa `keypressed`; para movimiento continuo, `is_down`. El mando queda para una fase posterior.

## `px.input` (desde 0.13, D-079)

Las acciones son opcionales: `px.keyboard`, `px.mouse` y `px.gamepad` siguen disponibles directamente. Define las acciones en `load()`; cada `run()` empieza y termina sin asociaciones.

| Miembro | Contrato |
| --- | --- |
| `bind(action, *controls)` | Crea la acción o añade controles sin repetirlos. Exige un nombre no vacío y al menos un control. Comprueba todos antes de modificar las asociaciones. |
| `unbind(action, *controls)` | Quita los controles indicados; sin controles elimina la acción. |
| `get_bindings(action)` | Copia de los nombres asociados, en el orden en que se añadieron; sirve para mostrar o cambiar controles. |
| `clear()` | Borra todas las acciones. |
| `is_down(action)` | `True` si cualquier control está pulsado; una palanca o gatillo desde 0,5. |
| `get_value(action)` | El mayor valor de sus controles, entre 0 y 1. Tecla y botón dan 0 o 1; palanca y gatillo son graduales. |
| `get_axis(negative, positive)` | Valor de la acción positiva menos la negativa, entre -1 y 1. |

Un control es una tecla por nombre (`"space"`), un botón del ratón (`"mouse:1"` a `"mouse:5"`), un botón de cualquier mando (`"pad:a"`) o de uno concreto (`"pad2:a"`), una palanca con sentido (`"pad:leftx+"`, `"pad:leftx-"`) o un gatillo (`"pad:triggerright"`). Los mandos se numeran desde 1. Una acción desconocida o un control inválido da `ValueError`; un nombre o control de tipo incorrecto, `TypeError`. `bind` no deja una acción a medias si falla un control.

## `px.mouse` (desde 0.3, D-032)

| Miembro | Contrato |
| --- | --- |
| `get_position()` | `(x, y)` del puntero en píxeles de la ventana, enteros. Al abrir la ventana, donde esté el puntero; después, según los eventos. Sin cámara: para coordenadas del mundo, sumar el desplazamiento de la cámara. |
| `get_x()`, `get_y()` | Cada coordenada por separado. |
| `is_down(*buttons)` | `True` si alguno está pulsado. Sin argumentos o con un valor que no es entero → `TypeError`; un entero fuera de 1–5 → `ValueError`. |
| `set_visible(visible)` | Desde 0.8 (D-061). Muestra u oculta el puntero del sistema sobre la ventana. Un valor que no es `bool` → `TypeError`. Cada `run` empieza con el puntero visible. |
| `set_cursor(cursor, x=0, y=0)` | Desde 0.13 (D-080). Cursor del sistema: `"arrow"`, `"hand"`, `"crosshair"`, `"ibeam"` o `"wait"`. Desde 0.15 (D-085), también una imagen de `new_sprite`, con la punta en `(x, y)` (enteros dentro de la imagen); se amplía con `px.window.set_scale` y se rehace al cambiar la escala. Nombre inválido o punta fuera de la imagen → `ValueError`; tipo incorrecto, o `x`/`y` con un cursor del sistema → `TypeError`; fuera de `run` → `RuntimeError`. Cada `run` intenta restaurar `"arrow"`; el controlador de vídeo ficticio puede no admitir cursores. |
| `set_position(x, y)` | Desde 0.15 (D-085). Lleva el puntero a `(x, y)` del juego; `get_position()` lo devuelve en seguida. No numérico → `TypeError`; infinito o `nan` → `ValueError`; fuera de `run` → `RuntimeError`. Si el sistema no deja mover el puntero, no pasa nada. |
| `is_visible()` | Desde 0.8 (D-061). `True` si el puntero del sistema se ve. |
| `set_grabbed(grabbed)`, `is_grabbed()` | Desde 0.10 (D-070). `True` impide que el puntero salga de la ventana. Un valor que no es `bool` → `TypeError`. Cada `run` empieza sin atrapar. |
| `set_relative_mode(enabled)`, `get_relative_mode()` | Desde 0.10 (D-070). `True` oculta el puntero y lo deja sin límites: el movimiento llega solo en `dx`, `dy` de `mousemoved`. Devuelve `True` si se aplicó y `False` si el sistema no tiene modo relativo (entonces `get_relative_mode()` es `False` y el ratón sigue como siempre; pasa, por ejemplo, con el vídeo ficticio de SDL en Windows). Un valor que no es `bool` → `TypeError`. Cada `run` empieza sin él. |

Botones: 1 izquierdo, 2 derecho, 3 central, 4 y 5 laterales. La rueda no es un botón: desde 0.6 se avisa con `wheelmoved(x, y)`. Si la ventana pierde el foco, el motor suelta los botones pulsados y llama a `mousereleased` por cada uno, como con el teclado. Al terminar `run`, la posición vuelve a `(0, 0)` y no hay botones pulsados.

## `px.graphics`

Solo funciona mientras `px.run()` está en marcha; fuera produce `RuntimeError` con la indicación de cargar en `load()` y dibujar en `draw()`.

| Miembro | Contrato |
| --- | --- |
| `set_color(r, g, b, a=1.0)` | Color de las formas y el texto siguientes; las imágenes no cambian (para teñirlas, `draw(..., color=)`). Canal fuera de `0.0–1.0` → `ValueError`. |
| `set_background_color(r, g, b)` | Color con el que el motor limpia la pantalla cada fotograma; negro por defecto. |
| `clear(r=None, g=None, b=None)` | Rellena la pantalla en ese momento. Desde 0.6 (D-049), sin argumentos usa el color de fondo (antes, negro); con los tres canales, ese color; con solo uno o dos → `TypeError`. |
| `rectangle(mode, x, y, width, height)` | `mode` es `"fill"` o `"line"`; otro valor → `ValueError`. |
| `circle(mode, x, y, radius)` | Desde 0.3 (D-032). Centro en `(x, y)`; `mode` como en `rectangle`. `radius` no numérico → `TypeError`; no positivo → `ValueError`. |
| `line(x1, y1, x2, y2)` | Desde 0.3. Línea de un píxel de grosor entre los dos puntos, ambos incluidos. |
| `new_sprite(path)` | Carga una imagen relativa a la carpeta del juego y devuelve un `Sprite` con `width`, `height` y `path`, de solo lectura desde 0.6 (D-049: asignarlos → `AttributeError`). Archivo ausente → `FileNotFoundError` con la ruta pedida y la carpeta del juego. |
| `draw(sprite, x=0, y=0, *, quad=None, flip_x=False)` | Desde 0.3, `x` e `y` valen 0 por defecto y también acepta un sistema de partículas (D-034); con partículas, `quad` o `flip_x` → `TypeError`. Dibuja el sprite con su esquina superior izquierda en `(x, y)`, respetando la transparencia. Exige un `Sprite`. Desde 0.2 (D-027): con `quad` dibuja solo ese recorte; un recorte que se sale de la imagen → `ValueError`, otro tipo → `TypeError`. Con `flip_x=True` lo dibuja volteado en horizontal ocupando el mismo rectángulo. Desde 0.6 (D-051) acepta además, solo por nombre, `angle=0`, `scale_x=1`, `scale_y=None`, `origin_x=0` y `origin_y=0`: el punto `(origin_x, origin_y)` de la imagen, en sus píxeles sin escalar, queda en `(x, y)`; `angle` gira alrededor de ese punto, en radianes y en el sentido de las agujas del reloj; `scale_y` vale `scale_x` si no se da; una escala negativa refleja la imagen alrededor del origen y una escala cero no dibuja nada. Valor no numérico → `TypeError`; infinito o `nan` → `ValueError`. La escala usa el vecino más próximo, para que el pixel art no se emborrone. Con partículas, cualquiera de ellos → `TypeError`. Desde 0.11 (D-073), `color=None`: `(r, g, b)` o `(r, g, b, a)` de 0 a 1 que multiplica los canales de la imagen, en todos los modos de mezcla; canal fuera de rango u otro número de canales → `ValueError`, otro tipo → `TypeError`; con partículas → `TypeError`. Desde 0.12 (D-074), `centered=False`: con `True`, el origen es el centro de la imagen o del recorte, igual que `origin_x=ancho / 2, origin_y=alto / 2`; junto a `origin_x` u `origin_y`, con partículas o con algo que no es `bool` → `TypeError`. |
| `new_quad(x, y, width, height)` | Desde 0.2 (D-027). Recorte de una imagen (`Quad` con `x`, `y`, `width`, `height`, de solo lectura desde 0.6). Enteros (`TypeError` si no); `x`, `y` no negativos y tamaño positivo (`ValueError`). Se comprueba contra la imagen al dibujar. |
| `new_font(path=None, size=16)` | Carga una fuente TrueType o, sin ruta, la incluida en PyPex: Noto Sans Bold (desde 0.5, D-042; antes, la de Pygame) al 0,6875 de `size`, como la antigua, para que el texto ocupe casi el mismo ancho. `size` entero positivo; `font.size` devuelve el valor pedido; `size` y `path` son de solo lectura desde 0.6. |
| `set_font(font)` | Fuente que usará `print`. Exige un `Font`. |
| `print(text, x, y)` | Escribe texto con la fuente y el color activos; sin `set_font` usa la fuente de 16 px. Acepta números u otros valores y los convierte a texto. |
| `printf(text, x, y, width, align="left")` | Desde 0.3 (D-035). Como `print`, pero parte el texto en líneas por palabras (y en cada `\n`) para no pasar de `width` píxeles; una palabra más larga que `width` ocupa su propia línea. Cada línea se alinea dentro de `width` con `align` (`"left"`, `"center"`, `"right"`; otro → `ValueError`). Las líneas se separan con el interlineado de la fuente. `width` no positivo → `ValueError`. |
| `font.measure(text)` | `(ancho, alto)` del texto en píxeles. |
| `get_width()`, `get_height()` | Resolución del juego: la de `px.run` o la última de `px.window.set_size`; no cambia en pantalla completa ni con `px.window.set_scale`. |
| `get_surface()` | Superficie de Pygame de la ventana, para casos avanzados (sustituye a `game.surface`, D-018). No aplica `translate`. |
| `translate(dx, dy)` | Desde 0.2 (D-026). Suma un desplazamiento a todo lo que se dibuje después: `rectangle`, `draw`, `print` y `TileMap.draw`; `clear` no se desplaza. Valores no numéricos → `TypeError`; desde 0.10, no finitos (`nan`, `inf`) → `ValueError`, como el resto de coordenadas de la cámara. Desde 0.14, lo mismo en las coordenadas y medidas de `rectangle`, `circle`, `ellipse`, `arc`, `line`, `print` y `printf`, con el nombre del argumento; antes salía el error interno de Python, en inglés. |
| `rotate(angle)` | Desde 0.10 (D-066). Gira lo que se dibuje después alrededor del (0, 0) actual, en radianes y en el sentido de las agujas del reloj; se acumula con `translate` y `scale` en el orden de las llamadas, como en LÖVE. No numérico → `TypeError`; no finito → `ValueError`. |
| `scale(sx, sy=None)` | Desde 0.10 (D-066). Amplía lo que se dibuje después; `sy` vale `sx` si no se da; negativo voltea; 0 → `ValueError`. Escala también el grosor de línea y el tamaño de las partículas (media geométrica de la escala), no el de `points`. |
| `transform_point(x, y)`, `inverse_transform_point(x, y)` | Desde 0.10 (D-066). Pasan un punto del dibujo a la pantalla del juego y al revés, con la transformación actual; `inverse_transform_point(*px.mouse.get_position())` da el punto del mundo bajo el ratón. |
| `push()`, `pop()` | Desde 0.2 (D-026). Guardan y recuperan la transformación (desde 0.10 incluye giro y escala). `pop()` sin `push()` previo → `RuntimeError`. No se apilan el color ni la fuente. |
| `origin()` | Desde 0.2 (D-026). Quita toda transformación. |
| `set_line_width(width)`, `get_line_width()` | Desde 0.7 (D-057). Grosor entero en píxeles (se redondea) de `line` y de los bordes `"line"` de `rectangle` y `circle`; empieza en 1 y se conserva entre fotogramas. Menor que 1 → `ValueError`; no numérico → `TypeError`. |
| `set_scissor(x, y, width, height)`, `set_scissor()` | Desde 0.7 (D-057). Solo se dibuja dentro del rectángulo, en coordenadas de la ventana sin `translate`; incluye `clear`. Sin argumentos lo quita. Algunos argumentos pero no los cuatro → `TypeError`; tamaño negativo → `ValueError`. Se quita al empezar cada fotograma y se conserva al cambiar de modo de ventana. |
| `set_blend_mode(mode)`, `get_blend_mode()` | Desde 0.7 (D-057). `"alpha"` mezcla según la transparencia (el de siempre); `"add"` suma al color de debajo el color multiplicado por su transparencia; `"multiply"` multiplica, y lo transparente cuenta como blanco (no cambia nada); `"replace"` copia el color sin mezclar ni transparencia. Afecta a formas, `draw` (imágenes y partículas) y `print`; no a `clear` ni a `TileMap.draw`. Otro modo → `ValueError`. Vuelve a `"alpha"` al empezar cada fotograma. |

| `polygon(mode, vertices)` | Desde 0.10 (D-065). `vertices`: lista plana `[x1, y1, x2, y2, …]` o de pares `[(x1, y1), …]`, al menos tres puntos; número impar de coordenadas, menos de tres puntos o par que no es de dos → `ValueError`; algo que no es lista ni tupla, o coordenada no numérica → `TypeError`. |
| `ellipse(mode, x, y, radius_x, radius_y)` | Desde 0.10 (D-065). Centro en `(x, y)`; radios positivos (`ValueError` si no). |
| `arc(mode, x, y, radius, start, end)` | Desde 0.10 (D-065). De `start` a `end` en radianes, en el sentido de las agujas del reloj, 0 a la derecha. `"fill"`: quesito con el centro; `"line"`: solo la curva, abierta. `start == end` no dibuja nada. |
| `points(vertices)` | Desde 0.10 (D-065). Un píxel del juego por punto (la misma lista que `polygon`, al menos uno); su tamaño no cambia con `scale`. |

| `new_canvas(width, height)` | Desde 0.10 (D-067). Un `Canvas` transparente de `width` × `height` píxeles del juego (enteros positivos; `TypeError`/`ValueError`). Su superficie se crea a la escala de la ventana de ese momento (`px.window.set_scale`), para dibujar nítido. Es un `Sprite`: se dibuja con `draw` (con `quad`, `flip_x`, `angle`, escala y origen) y tiene `width`, `height`, `get_width()`, `get_height()`, `clear(r=0, g=0, b=0, a=0)` (transparente por omisión) y `get_pixel`. |
| `set_canvas(canvas=None)`, `get_canvas()` | Desde 0.10 (D-067). Lo que se dibuje después va al canvas; sin argumento, a la pantalla. Conserva la transformación y quita el recorte. Otro tipo → `TypeError`. Dibujar un canvas en sí mismo → `ValueError`. Cada fotograma empieza dibujando en la pantalla. En un canvas, `"replace"` copia también la transparencia (un color con `a` 0 abre un agujero) y `"add"` suma también la opacidad. `get_surface()` es siempre la ventana; `get_width()`/`get_height()`, siempre el juego. |
| `sprite.get_pixel(x, y)`, `canvas.get_pixel(x, y)` | Desde 0.10 (D-068). Color `(r, g, b, a)` de 0 a 1 del píxel `(x, y)` en píxeles de la imagen o del juego. Enteros (`TypeError`); fuera → `ValueError`. |

Las formas usan el color actual con su transparencia, el grosor de línea, la mezcla y el recorte, y siguen la transformación (`translate`, `rotate`, `scale`). Con giro, un rectángulo se dibuja como polígono; con escala desigual, un círculo se dibuja como elipse. Las imágenes y el texto se escalan por el vecino más próximo y se giran con Pygame; una inclinación (escala desigual seguida de giro) no se puede representar y se pierde. Sin giro ni escala, el resultado es el mismo que hasta 0.9.

**Clases:** `Sprite`, `Canvas` (desde 0.10), `Font`, `Quad`, `ParticleSystem`, `Source`, `TileMap` y `Hit` se pueden usar en `isinstance` y en anotaciones de tipo, pero sus constructores no son API (D-049): se crean con `new_sprite`, `new_canvas`, `new_font`, `new_quad`, `new_particle_system`, `new_source`, `load` y `from_text`. `px.Rect` sí se crea directamente.

Cada fotograma empieza sin transformación y con la pila vacía, aunque el fotograma anterior terminara con un `push()` sin `pop()`. El redondeo al píxel se aplica después de desplazar. No hay caché implícita: cada `new_sprite` o `new_font` carga de nuevo. Los recursos se cargan en `load()`, no en `draw()`.

**Acceso avanzado:** con `get_surface()` y `import pygame` se puede dibujar lo que PyPex aún no cubre, desde `draw()`. Está prohibido presentar el fotograma, leer la cola de eventos, sustituir la ventana o cerrar Pygame mientras corre `px.run()`.

## `px.window` (desde 0.6, D-050)

Solo funciona con el juego en marcha (desde `load()`); fuera → `RuntimeError`.

| Miembro | Contrato |
| --- | --- |
| `set_fullscreen(enabled)` | Pone o quita la pantalla completa. `enabled` debe ser `bool` (`TypeError`). El juego conserva su resolución: se amplía al monitor con franjas negras si la proporción no coincide, y el ratón sigue dando coordenadas del juego. |
| `get_fullscreen()` | `True` en pantalla completa. Al empezar, `False`. |
| `set_title(title)`, `get_title()` | Título de la ventana; texto vacío o que no es texto → `ValueError`. |
| `set_size(width, height)` | Cambia la resolución del juego, como si se hubiera pasado a `px.run`. Enteros positivos (`ValueError`). Conserva la pantalla completa. |
| `set_icon(path)` | Desde 0.7 (D-058). Icono de la ventana, desde una imagen relativa a la carpeta del juego. Ausente → `FileNotFoundError` como `new_sprite`; ilegible → `ValueError`. |
| `get_desktop_size()` | Desde 0.7 (D-058). `(ancho, alto)` enteros del primer monitor. |
| `set_scale(scale)` | Desde 0.8 (D-062). La ventana mide la resolución del juego por `scale`, un entero (`TypeError` si no lo es, también con `bool`; `ValueError` si es menor que 1). Si no cabe en el primer monitor (ancho, y 90 % del alto), usa la mayor escala que quepa, como mínimo 1. Las coordenadas del juego no cambian: `get_width()`/`get_height()`, el dibujo, `translate`, `set_scissor`, el grosor de línea y el ratón siguen en píxeles del juego. Formas y texto se dibujan a la resolución de la ventana (la fuente, a `size × scale`); las imágenes se amplían por el vecino más próximo. `get_surface()` y `--screenshot` miden lo que la ventana. La pantalla completa conserva la escala; `set_size` también, salvo que la ventana nueva no quepa: entonces la baja como `set_scale`. Cada `run` empieza con escala 1. |
| `get_scale()` | Desde 0.8 (D-062). La escala que se usa; 1 al empezar. |

## `px.timer` (desde 0.6, D-052)

Solo funciona con el juego en marcha (desde `load()`); fuera → `RuntimeError`.

| Miembro | Contrato |
| --- | --- |
| `get_time()` | Segundos de juego desde que empezó `run`: la suma de los `dt` ya limitados. Con `--headless` avanza exactamente 1/60 por fotograma. En `load()`, `0.0`. |
| `get_delta()` | El `dt` del fotograma actual, el mismo que recibe `update`; `0.0` en `load()`. |
| `get_fps()` | Entero: fotogramas por segundo según los `dt` del último segundo; `0` antes del primer fotograma. |

## `px.save` (desde 0.7, D-056)

Solo funciona con el juego en marcha (desde `load()`; también en `quit()`); fuera → `RuntimeError`. `name` es un nombre de archivo simple; con carpetas, `\ / : * ? " < > |`, vacío o empezando por punto → `ValueError`. Desde 0.14 también si termina en punto o espacio o es un nombre reservado de Windows (`con`, `prn`, `aux`, `nul`, `com0`–`com9`, `lpt0`–`lpt9`, con o sin extensión), para que el juego guarde igual en todos los sistemas.

| Miembro | Contrato |
| --- | --- |
| `write(name, data)` | Guarda `data` como JSON UTF-8 en el archivo `name` de la carpeta de guardado, que crea si falta. Escribe a un temporal y lo renombra: o queda el guardado nuevo entero o el anterior. Datos que JSON no admite (conjuntos, objetos, `nan`) → `TypeError`. |
| `read(name, default=None)` | Lo guardado, o `default` si no existe. Archivo que no es JSON → `ValueError` con la ruta. |
| `exists(name)`, `remove(name)` | `True` si existe; `remove` lo borra y devuelve si existía. |
| `get_folder()` | Ruta de la carpeta como texto; puede no existir antes del primer `write`. |

`name` debe ser texto (`TypeError`) simple: no vacío, sin empezar por punto, sin `\ / : * ? " < > |` ni caracteres de control (`ValueError`). La carpeta es, por orden: `PYPEX_SAVE_DIR` si está definida; una temporal que se borra al terminar `run` con `--headless`; o la de datos del usuario (`%APPDATA%` en Windows, `$XDG_DATA_HOME` o `~/.local/share` en Linux, `~/Library/Application Support` en macOS) más el título de `px.run` sin los caracteres prohibidos en nombres de archivo.

## `px.gamepad` (desde 0.7, D-059)

| Miembro | Contrato |
| --- | --- |
| `is_down(button, gamepad=1)` | `True` si el botón está pulsado en ese mando; `False` si no está conectado o fuera de `run`. |
| `get_axis(axis, gamepad=1)` | Palancas de -1 a 1 y gatillos de 0 a 1; un valor absoluto menor que 0,15 da 0 y el resto se reescala desde ese borde. 0 si el mando no está conectado. |
| `get_count()` | Mandos conectados. |
| `vibrate(strength, duration, gamepad=1)` | Desde 0.10 (D-064). Los dos motores con `strength` de 0 a 1 durante `duration` segundos (como máximo 65,535); devuelve `True` si vibra, `False` si el mando no está conectado o no tiene motores. Sustituye a la vibración anterior; `strength` o `duration` 0 la paran. Fuera de rango, o duración negativa, infinita o `nan` (desde 0.15) → `ValueError`; no numérico → `TypeError`. |

Botón o eje desconocido → `ValueError` con la lista válida; `gamepad` que no es un entero desde 1 → `ValueError`. Los mandos toman el número libre más bajo al conectarse y lo conservan hasta desconectarse. Funciones del juego: `gamepadpressed(gamepad, button)`, `gamepadreleased(gamepad, button)`, `gamepadadded(gamepad)` y `gamepadremoved(gamepad)`; llegan, como las de teclado, antes de `update` y también a la escena de arriba. Los mandos ya conectados al empezar avisan con `gamepadadded` en el primer fotograma. Al terminar `run` no queda ningún mando.

## `px.math` (desde 0.10, D-070)

| Miembro | Contrato |
| --- | --- |
| `noise(x, y=None, z=None)` | Ruido de Perlin en 1, 2 o 3 dimensiones, de 0 a 1, como `love.math.noise`: puntos cercanos dan valores parecidos y el mismo punto da siempre el mismo valor, en cualquier equipo y versión de Python (permutación fija). Sin semilla: otro mundo se consigue sumando un número a las coordenadas. `z` sin `y` → `TypeError`; no numérico → `TypeError`; `nan` o infinito → `ValueError`. Funciona fuera de `run`. |

Para lo demás (raíces, ángulos, azar), el `math` y el `random` de Python.

## `px.physics` (desde 0.11, D-072)

Necesita el extra `pypex-engine[physics]` (pymunk); `import pypex` no lo carga. Sin él, `new_world` → `ModuleNotFoundError` con la orden de instalación. Píxeles, radianes e `y` hacia abajo. Funciona fuera de `run`, salvo `debug_draw`. Guía: [`fisica.md`](fisica.md).

| Miembro | Contrato |
| --- | --- |
| `new_world(gravity_x=0, gravity_y=0)` | Mundo vacío; gravedad en px/s². |
| `new_body(world, x, y, kind="dynamic")` | Cuerpo `"dynamic"`, `"static"` o `"kinematic"`; otro → `ValueError`. Sin formas tiene masa 1 y no choca. |
| `new_circle(body, radius, …)`, `new_rectangle(body, width, height, …)`, `new_polygon(body, vertices, …)` | Forma centrada en el cuerpo (el polígono, en coordenadas del cuerpo y convexo; si no → `ValueError`). Por nombre: `density=1`, `friction`, `restitution`, `sensor=False`, `data=None` y, desde 0.13 (D-076), `group=None`: las formas con el mismo `group` (un nombre o número; algo que no se puede usar de clave → `TypeError`) no chocan entre sí ni se avisan, pero sí con las demás; los rayos y `query_point` las ven. Por defecto, `friction` 0,7 y `restitution` 0 en cuerpos `"dynamic"`, y 1 y 1 en los demás; en un choque se multiplican los de las dos formas. |
| `new_edge(world, x1, y1, x2, y2, …)` | Línea fija en un cuerpo `"static"` nuevo. En lugar del mundo admite un cuerpo `"static"` o `"kinematic"`, con la línea medida desde él; uno `"dynamic"` → `ValueError`. Sin `density`. |
| `new_revolute_joint(a, b, x, y)` | Bisagra en un punto del mundo. |
| `new_rope_joint(a, b, x1, y1, x2, y2, length)` | Distancia máxima entre un punto de `a` y otro de `b`, dados en coordenadas del mundo. |
| `new_spring_joint(a, b, x1, y1, x2, y2, *, length=None, frequency=4, damping=0.5)` | Desde 0.12 (D-075). Muelle entre un punto de `a` y otro de `b`, dados en coordenadas del mundo. `length`: largo en reposo; sin él, el que tiene al crearlo. `frequency`: oscilaciones por segundo, mayor que 0 y hasta 30. `damping`: 0 no se frena y 1 vuelve sin pasarse. Los dos se convierten en fuerza con la masa que tienen los cuerpos en ese momento. Fuera de rango → `ValueError`. |
| `debug_draw(world)` | Contorno de todas las formas, con el color actual. |
| Mundo | `update(dt)`: pasos fijos de 1/120 s; el resto queda para la siguiente llamada. `set_callbacks(begin=None, end=None)`: sustituye los dos; se llaman con las dos formas, en cualquier orden, al acabar el paso en que ocurre; un error dentro llega al juego; cada `end` tiene su `begin`, y una forma ya destruida no da `begin`. `raycast(x1, y1, x2, y2, *, ignore_group=None)`: `(forma, x, y, nx, ny)` de lo primero que toca, sin sensores, o `None`; desde 0.13, `ignore_group` omite las formas de ese grupo (un nombre o número, igual que `group=`). `query_point(x, y)`: lista de formas, con sensores. `get_bodies()`, con los de `new_edge`. `get_space()`: el `pymunk.Space`. |
| Cuerpo | `get_position`, `set_position`, `get_angle`, `set_angle`, `get_velocity`, `set_velocity`, `get_angular_velocity`, `set_angular_velocity`, `get_mass` (infinita si no es `"dynamic"`), `apply_impulse(ix, iy, x=None, y=None)`, `apply_force(fx, fy)` (dura hasta el siguiente `world.update`), `get_body()` (el `pymunk.Body`), `is_destroyed()` y `destroy()`, que quita también formas y uniones y se puede repetir. |
| Forma y unión | Forma: `data` (del juego) y `get_body()`. Unión: `destroy()`. Bisagra, desde 0.12 (D-075): `set_motor(speed, torque=None)` hace girar `b` respecto a `a` a `speed` rad/s, con `torque` como fuerza de giro máxima (sin límite si no se da; 0 la deja libre); negativa → `ValueError`, y en una unión destruida → `ValueError`. En las uniones, `a` puede ser el mundo; los cuerpos unidos no chocan entre sí; hace falta uno `"dynamic"`. |

Crear formas o uniones en un cuerpo destruido → `ValueError`. Lo que se añade directamente al `pymunk.Space` choca, pero no sale en `set_callbacks`, `raycast` ni `query_point`. Los objetos de pymunk dependen de pymunk, no de la política de versiones.

## `px.system` (desde 0.7, D-056)

| Miembro | Contrato |
| --- | --- |
| `get_os()` | `"linux"`, `"windows"` o `"macos"`; funciona también fuera de `run`. |
| `get_clipboard_text()`, `set_clipboard_text(text)` | Desde 0.10 (D-070). Lee y escribe texto en el portapapeles del sistema (`pygame.scrap`); vacío → `""`. Solo con el juego en marcha (desde `load`): fuera → `RuntimeError`. `text` que no es `str` → `TypeError`. |
| `open_url(url)` | Abre la dirección en el navegador y devuelve si se pudo. Solo `http://` y `https://` con servidor; otra → `ValueError`; no texto → `TypeError`. Con `--headless` no abre nada y devuelve `False`. |

## `px.audio` (desde 0.2, D-023)

Solo carga sonidos mientras `px.run()` está en marcha; fuera produce `RuntimeError` con la indicación de cargar en `load()`.

| Miembro | Contrato |
| --- | --- |
| `new_source(path)` | Carga un WAV u OGG relativo a la carpeta del juego y devuelve un `Source`. Archivo ausente → `FileNotFoundError` con la ruta pedida y la carpeta; archivo ilegible → `ValueError`. |
| `source.play()` | Reproduce desde el principio; si ya sonaba, se reinicia. Si estaba en pausa, reanuda. |
| `source.stop()`, `source.pause()` | Detiene, o pausa hasta el siguiente `play()`. |
| `source.is_playing()` | `True` mientras suena; `False` en pausa, detenido o terminado. |
| `source.set_looping(bool)`, `is_looping()` | Repetición sin fin; se aplica en el siguiente `play()`. |
| `source.set_volume(v)`, `get_volume()` | Volumen propio de `0.0` a `1.0`; fuera de rango → `ValueError`, otro tipo → `TypeError`. El volumen real es el propio por el general. |
| `source.get_duration()`, `source.path` | Duración en segundos (con el tono actual) y ruta resuelta. En una fuente `"stream"`, la duración lee el archivo entero la primera vez. |
| `new_source(path, kind="static")` | Desde 0.10 (D-069). `"static"` carga el sonido entero en memoria (lo de siempre); `"stream"` lo lee a trozos mientras suena, con `pygame.mixer.music`: solo suena una fuente `"stream"` a la vez y tocar otra para la anterior; un archivo que no se puede leer da `ValueError` al tocarlo. Otro `kind` → `ValueError`; no texto → `TypeError`. `source.kind` dice cuál es. |
| `source.set_pan(pan)`, `get_pan()` | Desde 0.10 (D-069). De -1 (izquierda) a 1 (derecha), 0 al centro: el lado contrario baja de forma lineal y el propio queda a tope. Se aplica ya si suena y en cada `play()`. Fuera de rango → `ValueError`; no numérico → `TypeError`; en `"stream"` → `ValueError`. |
| `source.set_pitch(pitch)`, `get_pitch()` | Desde 0.10 (D-069). De 0,25 a 4; 1 normal. Remuestrea el sonido (más agudo y más corto, o más grave y más largo, como una cinta) y se aplica en el siguiente `play()`. Se calcula al llamarla, no al tocar, y se guardan los 8 últimos tonos de cada fuente. Desde 0.13 (D-077), en un bucle (`set_looping(True)`) con tono distinto de 1 el sonido va a trozos de 0,07 s que se preparan en cada fotograma, y el tono cambia mientras suena, con unos 0,1 s de retraso; el primer tono distinto de 1 en un bucle que ya suena lo vuelve a empezar. Si un fotograma tarda más de unos 0,14 s, el bucle se calla hasta el siguiente. Fuera de rango → `ValueError`; no numérico → `TypeError`; en `"stream"` → `ValueError`. En modo silencioso solo se guarda el valor. |
| `set_volume(v)`, `get_volume()` | Volumen general de todos los sonidos. Vuelve a `1.0` en cada `run`. |
| `stop()` | Detiene todos los sonidos. |
| `is_available()` | `True` si hay salida de audio. |

**Modo silencioso:** si Pygame no puede abrir el mezclador, `new_source` sigue comprobando el archivo pero devuelve un `Source` que no suena: `play()` no hace nada, `is_playing()` es `False` y `get_duration()` es `0.0`. El juego no necesita comprobar nada. Al terminar `run`, todos los sonidos se detienen y pasan a modo silencioso: usarlos después no falla ni suena (corregido en P02-07).

Un mismo `Source` suena una sola vez a la vez; para superponer el mismo efecto, carga varias copias.

## `px.tilemap` (desde 0.2, D-025)

| Miembro | Contrato |
| --- | --- |
| `load(path, tile_size=32)` | Lee un archivo de texto UTF-8 relativo a la carpeta del juego. Solo durante `run` (`RuntimeError` fuera). Archivo ausente → `FileNotFoundError` con ruta y carpeta. |
| `from_text(text, tile_size=32)` | Igual, desde un texto; funciona sin el juego en marcha. |
| Formato | Un carácter por casilla, una línea por fila. Se ignoran las líneas vacías al principio y al final. Todas las filas deben medir lo mismo (`ValueError` indicando la fila); un mapa vacío o `tile_size` no positivo → `ValueError`; texto de otro tipo → `TypeError`. |
| `map.width`, `map.height` | Columnas y filas. `pixel_width`, `pixel_height`: tamaño en píxeles. `tile_size`, `path`. |
| `map.get(col, row, default=".")` | Carácter de la casilla; fuera del mapa devuelve `default`. |
| `map.set(col, row, char)` | Cambia una casilla. `char` debe ser un solo carácter (`ValueError`); fuera del mapa → `IndexError`. |
| `map.find(char)` | Lista de `(col, row)` con ese carácter, recorriendo fila a fila. |
| `map.inside(col, row)` | `True` si la casilla existe. |
| `map.cell_at(x, y)` | Casilla que contiene el píxel (redondeo hacia abajo; puede quedar fuera del mapa). |
| `map.cell_rect(col, row)` | `Rect` en píxeles de la casilla. |
| `map.cells_in(rect)` | Casillas que se solapan con un `Rect`, incluidas las de fuera del mapa. Igual que `Rect.overlaps`, tocar un borde no cuenta. |
| `map.move(rect, dx, dy, solid="#")` | Desde 0.2 (D-028). Mueve `rect` (un `px.Rect`, que se modifica) `dx` en horizontal y después `dy` en vertical, en pasos de `tile_size / 2` como mucho. Al entrar en una casilla cuyo carácter está en `solid`, se detiene en ese eje pegado a ella. Devuelve un `Hit` con `left`, `right`, `top`, `bottom`; `bool(hit)` es verdadero si chocó por algún lado. Fuera del mapa nada es sólido. Si `rect` ya empieza dentro de una casilla sólida, el resultado no está definido. `rect` que no es `Rect`, `dx`/`dy` no numéricos o `solid` que no es texto → `TypeError`. |
| `map.find_path(start, goal, solid="#")` | Desde 0.3 (D-033). Camino más corto entre dos casillas `(col, row)` en 4 direcciones, sin pisar caracteres de `solid`. Devuelve la lista de casillas de `start` a `goal`, ambas incluidas (`[start]` si son la misma), o `None` si no hay camino o `goal` es sólida. `start` puede ser sólida. Entre caminos igual de cortos elige siempre el mismo (vecinos en orden derecha, abajo, izquierda, arriba). Casilla que no es una tupla de dos enteros, o `solid` que no es texto → `TypeError`; casilla fuera del mapa → `ValueError`. |
| `map.draw(images, x=0, y=0)` | Dibuja con `px.graphics.draw` la imagen de cada carácter que aparezca en `images`; los demás no se dibujan. `(x, y)` es la esquina del mapa. Solo recorre las casillas visibles. |

Desde 0.14 (D-063), `get`, `set`, `inside` y `cell_rect` dan `TypeError` si `col` o `row` no son enteros (también con `True` o `1.0`), y `cell_at` y `move` dan `ValueError` con `nan` o infinito. Antes, `inside(1.5, 0)` devolvía un booleano y `get(True, 0)` leía la casilla 1.

Columnas de izquierda a derecha y filas de arriba abajo, desde 0. Qué es sólido, peligroso o recogible lo decide el juego.

## Partículas (desde 0.3, D-034)

`px.graphics.new_particle_system(**ajustes)` devuelve un sistema. Ajustes, todos opcionales:

| Ajuste | Por defecto | Contrato |
| --- | --- | --- |
| `colors` | `[(1, 1, 1)]` | Lista no vacía de `(r, g, b)` o `(r, g, b, a)` con canales de 0 a 1; cada partícula toma uno al azar. |
| `life` | `(0.5, 1.0)` | Segundos; mayor que 0. |
| `speed` | `(50, 100)` | Píxeles por segundo; 0 o más. |
| `direction` | `(0, 360)` | Grados: 0 derecha, 90 abajo, 180 izquierda, 270 arriba. |
| `size` | `(2, 4)` | Lado del cuadrado en píxeles; 1 o más. |
| `gravity` | `0` | px/s² hacia abajo (negativo: hacia arriba). |
| `limit` | `1000` | Máximo de partículas vivas; las que no caben al emitir no se crean. |
| `end_size` | `None` | Desde 0.15 (D-086). Lado al final de la vida, 1 o más; el tamaño cambia poco a poco desde `size`. |
| `end_color` | `None` | Desde 0.15. Color `(r, g, b)` o `(r, g, b, a)` al final de la vida; el color cambia en 16 niveles, a la vez que la transparencia. |
| `spin` | `0` | Desde 0.15. Giro en grados por segundo (negativo: al otro lado). Con giro, cada partícula nace con un ángulo al azar y se dibuja girada en pasos de 15°; sin él, todas derechas. |
| `damping` | `0` | Desde 0.15. Freno: en cada `update` la velocidad se divide por `1 + damping·dt`. 0 o más. |
| `rate` | `0` | Desde 0.15. Partículas por segundo que lanza `update` desde `set_position`; guarda las fracciones entre fotogramas. 0 o más. |

Los rangos aceptan un número o un par `(mínimo, máximo)`; cada partícula toma un valor al azar dentro (módulo `random` de Python). Un par con el mínimo mayor que el máximo, fuera de los límites, o con infinitos o `nan` (también en `gravity`, desde 0.15), → `ValueError`; un tipo incorrecto, también un canal de color que no es un número, → `TypeError`.

| Método | Contrato |
| --- | --- |
| `system.emit(count, x, y)` | Lanza `count` partículas desde `(x, y)`. `count` no entero, o `x` e `y` no numéricos → `TypeError`; `count` negativo, o `x` e `y` infinitos o `nan` → `ValueError`. |
| `system.update(dt)` | Suma la gravedad a la velocidad, mueve, envejece y quita las que superan su vida. `dt` no numérico → `TypeError`; negativo, infinito o `nan` → `ValueError` (desde 0.15). |
| `system.set_position(x, y)`, `get_position()` | Desde 0.15. Punto desde el que lanza `rate`; `(0, 0)` al crearlo. Mismos errores que `emit`. |
| `system.set_rate(rate)`, `get_rate()` | Desde 0.15. Cambia `rate`; 0 deja de lanzar. Negativo, infinito o `nan` → `ValueError`; no numérico → `TypeError`. |
| `system.count()` | Partículas vivas. |
| `system.clear()` | Las quita todas. |

Se dibujan con `px.graphics.draw(system, x=0, y=0)`: `(x, y)` desplaza todo el sistema y la cámara se aplica como al resto. La opacidad baja de forma lineal con la edad, en 16 niveles. Un sistema puede crearse fuera de `run`; dibujarlo exige el juego en marcha.

## Mensajes de error (desde 0.4, D-037)

Se aplican en `px.run()`, así que valen igual con `python main.py` que con `pypex run`. Ninguno silencia una excepción.

| Caso | Contrato |
| --- | --- |
| Nombre parecido | Si el juego no define una función de PyPex (`update`…) pero sí otra de nombre parecido (`updte`, `Draw`, `key_pressed`, `mouse_pressed`: igual sin `_` ni mayúsculas, o con una similitud de al menos 0.85), se escribe en la salida de errores `PyPex: aviso: archivo, línea N: la función updte se parece a update, pero PyPex solo llama a update. ¿Querías escribir def update(dt):?`. El juego sigue. Si la función de PyPex existe, no hay aviso. |
| Parámetros | Antes de abrir la ventana se comprueba que cada función acepta lo que recibirá: `load()`, `update(dt)`, `draw()`, `keypressed(key)`, `keyreleased(key)`, `mousepressed(x, y, button)` y `mousereleased(x, y, button)`. Valen valores por defecto y `*args`. Si no, `TypeError: update debe recibir dt (escribe def update(dt):); tu juego la define como update() en main.py, línea 22.` Las funciones sin firma legible (de C) no se comprueban. |
| Recurso que falta | Los `FileNotFoundError` de `new_sprite`, `new_font`, `new_source` y `px.tilemap.load` terminan con ` ¿Quisiste decir 'assets/grass.png'?` si en la carpeta del juego hay un archivo cuya ruta relativa se parece (similitud de al menos 0.6; se ignoran carpetas ocultas y `__pycache__`). |
| Dónde está el error | Si la excepción sale del motor u otra biblioteca, se le añade una nota (Python 3.11 o posterior, `add_note`) con la última línea de un archivo de la carpeta del juego: `En tu juego: main.py, línea 17, en load():` y el código de esa línea. Si la traza ya termina en el juego, no se añade nada. |

Las rutas de los mensajes son relativas a la carpeta actual cuando están dentro de ella, con `/` en todos los sistemas.

## Comando `pypex` (desde 0.4, D-036)

Al instalar el paquete aparece el comando `pypex`; `python -m pypex` es equivalente. Las órdenes y opciones van en inglés y los mensajes en español. Código de salida: 0 si todo fue bien, 1 si el juego falló o hubo errores, 2 si la orden está mal escrita, 130 si se interrumpe con Ctrl+C (con `--watch`, Ctrl+C es la forma normal de salir y da 0).

| Orden | Contrato |
| --- | --- |
| `pypex new carpeta` | Crea `main.py` (unas 50 líneas comentadas: personaje que se mueve con flechas o WASD, Escape para salir), `README.md`, `AGENTS.md` (desde 0.14) y `assets/player.png` (32×32, dibujado por PyPex). Si la carpeta existe y no está vacía, no toca nada y sale con 1. |
| `pypex run [carpeta o archivo]` | Ejecuta `main.py` de la carpeta (por defecto, la actual) o el archivo indicado como lo haría `python archivo.py`: `__name__ == "__main__"`, la carpeta del juego al principio de `sys.path` y `sys.argv[0]` el archivo. Si el archivo termina sin llamar a `px.run()`, lo dice y sale con 1. Si el juego lanza una excepción, muestra la traza completa sin las líneas del lanzador y sale con 1. |
| `--frames N` | Cierra después de `N` fotogramas completos (entero positivo). |
| `--headless` | Sin ventana ni sonido (`SDL_VIDEODRIVER` y `SDL_AUDIODRIVER` a `dummy`) y con `dt` fijo de 1/60 s sin esperar: tan rápido como se pueda y repetible. Sin `--frames`, el juego sigue hasta `px.quit()`. |
| `--screenshot archivo.png` | Al terminar con normalidad, guarda el último fotograma dibujado (crea las carpetas que falten). Ruta relativa a la carpeta actual. |
| `--seed N` | `random.seed(N)` antes de ejecutar el juego. Con `--headless`, dos ejecuciones con la misma semilla dan la misma captura. |
| `--press tecla@N[+M]` | Desde 0.14 (D-083). Simula una tecla: `keypressed` y `is_down` en el fotograma `N` (el primero es 1), antes de `update`, y `keyreleased` `M` fotogramas después (1 si falta). Se repite para varias teclas. El nombre es el de `px.keyboard.is_down`; un nombre, fotograma o duración inválidos (menores que 1) salen con 2. No genera `textinput`. Lo que caiga después de `--frames` no ocurre. Se combina con `--headless` para partidas repetibles. |
| `--stats` | Dibuja arriba a la izquierda, encima de todo y sin cámara, `60 FPS · update 1.2 ms · draw 3.4 ms · peor 6.1 ms`: medias del último segundo de tiempo real y el peor `update` + `draw`. No cambia el color, la fuente ni el desplazamiento del juego. Sale en `--screenshot`. |
| `--profile` | Al cerrar, lista con `cProfile` las 15 funciones de archivos de la carpeta del juego con más tiempo total: llamadas, tiempo propio y tiempo total en ms. |
| `--watch` | Ejecuta el juego en un proceso nuevo y lo reinicia cuando cambia (fecha de modificación, revisada cada 0,5 s) un `.py`, imagen, sonido, `.txt`, fuente o `.json` de la carpeta; varios cambios seguidos reinician una vez. Si el juego termina o falla, sigue esperando al siguiente cambio. Ctrl+C sale. Los archivos que escriba el propio juego (salvo `--screenshot`) también lo reinician. |
| `pypex doctor [carpeta o archivo]` | Revisa el entorno (Python, PyPex, pygame-ce, entorno virtual, comando en el `PATH`, vídeo y sonido) y, si se indica, el proyecto: que `main.py` y los demás `.py` de su carpeta se pueden leer, que `main.py` llama a `px.run()`, nombres y parámetros de las funciones de `main.py` y, desde 0.5, de cada archivo del proyecto que se pasa a `px.scene.switch` o `push`, recursos de todos esos archivos, que existen las imágenes, fuentes, sonidos y mapas pedidos con texto fijo o con f-strings (al menos un archivo debe encajar), que esos mapas tienen filas del mismo ancho y, si no hubo errores, que el juego arranca y dibuja 60 fotogramas con `--headless`. Cada línea es `[ok]`, `[aviso]`, `[error]` u `[omitido]`. Sale con 1 si hay algún error y con 0 si solo hay avisos. |
| `pypex export [carpeta] [--name NOMBRE] [--output CARPETA] [--console]` | Desde 0.6 (D-054). Revisa el proyecto como `doctor` (sale con 1 si hay errores) y crea con PyInstaller en modo carpeta `CARPETA/NOMBRE-linux/` o `-windows/` (según el sistema en que se ejecuta) y su `.zip`. Por defecto `carpeta` es la actual, `NOMBRE` el título literal de `px.run` (si no hay, el nombre de la carpeta; sin `\/:*?"<>|` ni caracteres de control; desde 0.14, un nombre reservado de Windows lleva `_` delante) y `CARPETA` es `carpeta/exportado`; una exportación anterior con el mismo nombre se sustituye; desde 0.14, si en su lugar hay una carpeta sin `AVISOS.txt` y `_internal/` o un `.zip` sin `NOMBRE-linux/AVISOS.txt`, sale con 1 antes de empezar y no toca nada. Copia en `_internal/`, con su ruta relativa, todos los archivos de la carpeta salvo `.py`, `.pyc`, carpetas ocultas, `__pycache__`, `exportado/`, entornos virtuales y la carpeta de salida. Añade `LICENCIAS/` (un texto por componente) y `AVISOS.txt` (componentes, licencias, dónde está el código de PyPex y de lo LGPL); copia `LICENSE*` de la carpeta. Si alguna biblioteca de `_internal/` no está en la tabla de componentes conocidos, no deja nada en la salida y sale con 1 nombrándola. El módulo `readline` no se incluye (GPL, solo sirve en la terminal). Sin PyInstaller (`pip install "pypex-engine[export]"`) sale con 1 y lo dice. `--console` deja la consola en Windows. |
| `pypex mcp [carpeta]` | Desde 0.14 (D-082). Servidor MCP por entrada y salida estándar hasta que el cliente cierra la entrada; 1 si la carpeta no existe. Herramientas `api(query="")`, `new(folder)`, `doctor(folder)` y `run(folder, frames=60, seed=None)`; `frames` de 1 a 3600. `folder` es relativa a la carpeta del servidor (por defecto, la actual) y no puede salir de ella, tampoco por enlaces simbólicos. Un fallo del juego o un argumento malo vuelve como resultado con `isError`. No forma parte de la API del juego. |
| `pypex version` | Una línea con las versiones de PyPex, pygame-ce, SDL y Python y el sistema. |

## Colisión rectangular: `px.Rect`

`Rect(x, y, width, height)` en píxeles (D-021), con `left`, `top`, `right`, `bottom`, `overlaps(other)`, `copy()` y `as_tuple()`. Desde 0.3, `contains(x, y)` (D-035): `True` si `left <= x < right` y `top <= y < bottom`; coordenadas no numéricas → `TypeError`. Solo colisionan rectángulos que comparten área positiva; tocarse por el borde no cuenta. Dimensiones negativas → `ValueError`; comparar con otro tipo → `TypeError`.

## Escenas: `px.scene` (desde 0.5, D-039)

Opcionales. Un juego sin escenas no cambia: `px.scene.current()` devuelve `None` y nada más ocurre.

| Miembro | Contrato |
| --- | --- |
| `px.scene.switch(scene, *args, **kwargs)` | Comprueba la escena; quita todas las de la pila, de arriba abajo, llamando a su `leave()`; pone `scene`, llama a su `load()` si es la primera vez en este `run` y a `enter(*args, **kwargs)`. |
| `px.scene.push(scene, *args, **kwargs)` | Comprueba la escena; llama a `pause()` de la de arriba (si hay); pone `scene` con `load()` (primera vez) y `enter(*args, **kwargs)`. |
| `px.scene.pop()` | Quita la de arriba (`leave()`) y llama a `resume()` de la que queda. Con menos de dos escenas → `RuntimeError`. |
| `px.scene.current()` | La escena de arriba tal como se pasó, o `None`. |

- **Qué es una escena:** un módulo, un diccionario o un objeto, como el `game` de `px.run`. Una clase → `TypeError` que pide una instancia; texto, número o `None` → `TypeError`.
- **Sus funciones:** las del juego (`load`, `update(dt)`, `draw`, `keypressed(key)`, `keyreleased(key)`, `mousepressed(x, y, button)`, `mousereleased(x, y, button)`, y desde 0.6 `textinput(text)`, `wheelmoved(x, y)` y `quit()`) y `enter` (cualquier parámetro), `leave()`, `pause()` y `resume()`. `quit` solo se llama en la escena de arriba. Todas opcionales. Se comprueban al pasar la escena a `switch` o `push`, con los mismos mensajes que `px.run` (D-037); los avisos de nombres parecidos usan, para `enter`, `leave`, `pause` y `resume`, solo coincidencia sin mayúsculas ni `_`.
- **Quién recibe qué en cada fotograma:** los avisos de teclado y ratón y `update(dt)` van a las funciones de `px.run` y después a la escena de arriba. `draw` del juego y después el de **todas** las escenas, de abajo arriba; antes de cada escena se anula el desplazamiento de `translate` y la pila de `push`/`pop` de `graphics` (el color y la fuente se conservan).
- **Cambios inmediatos:** tras `switch`, `push` o `pop`, lo que quede del fotograma (más avisos, `draw`) va a la pila nueva.
- Fuera de `px.run` → `RuntimeError`. Al terminar `run`, la pila se vacía sin llamar a `leave`; `load` volverá a llamarse en el siguiente `run`. Hasta entonces el motor conserva cada escena usada, para llamar a `load` una vez por objeto.

## Organizar un juego más grande

El motor no impone entidades ni clases. Lo habitual es:

- **Pantallas:** con pocas, una variable `state = "start"` y un `if` en `update`, `draw` y `keypressed`. Con más, escenas (desde 0.5): un archivo por pantalla, con lo compartido en un módulo propio (`estado.py`) que se usa con `import estado`. Ver `docs/tutorial/escenas.md`.
- **Objetos del juego:** diccionarios o listas (`enemies = [{"x": 10, "y": 20}]`), o clases propias si el autor las prefiere. El motor no las necesita.

## Política de versiones (desde 0.5.0, D-045)

PyPex sigue el [versionado semántico](https://semver.org/lang/es/):
`MAYOR.MENOR.PARCHE`.

**Qué es la API pública:** los nombres de `__all__` de `pypex` y de cada
módulo (`px.graphics`, `px.keyboard`, `px.mouse`, `px.audio`, `px.tilemap`,
`px.scene`), los métodos y atributos sin `_` de los objetos que devuelven
(`Sprite`, `Font`, `Quad`, `Source`, `TileMap`, `Hit`, `Rect`, el sistema de
partículas), las funciones que escribe el juego, el comando `pypex` y sus
opciones, y el comportamiento descrito en este contrato. Todo lo que empieza
por `_` y los nombres que no están en `__all__` (por ejemplo
`graphics.DEFAULT_FONT_SIZE` o `keyboard.name`) son internos y pueden cambiar
sin aviso. El texto exacto de los mensajes de error no es API: puede
mejorarse en cualquier versión; su tipo de excepción, sí.

**Qué garantiza cada versión desde 1.0:**

| Versión | Puede… | No puede… |
| --- | --- | --- |
| Parche (1.0.x) | Corregir errores, mejorar mensajes y documentación. | Añadir ni cambiar API. |
| Menor (1.x) | Añadir API; marcar algo como obsoleto. | Quitar ni cambiar el comportamiento documentado de lo que existe. |
| Mayor (2.0) | Quitar lo que estuvo obsoleto al menos una versión menor. | Quitar algo sin haberlo marcado antes. |

**Obsolescencia:** lo que vaya a desaparecer sigue funcionando, emite un
`DeprecationWarning` que dice qué usar en su lugar y desde qué versión, y se
anota en `CHANGELOG.md` y en este contrato.

**Antes de 1.0 (0.x):** una versión menor puede cambiar la API si hace falta,
siempre con decisión registrada, entrada en `CHANGELOG.md` y explicación de
cómo adaptarse. La revisión final de la API (P10-04) es la última ocasión de
hacerlo sin pasar por la obsolescencia.

**Excepción:** `px.graphics.get_surface()` devuelve una superficie de
pygame-ce; lo que se haga con ella depende de pygame-ce, no de esta política.

## Comportamientos que se prueban

1. `load` ocurre una vez antes del primer fotograma; el orden del fotograma coincide con este contrato (`tests/test_run.py`).
2. Todas las funciones son opcionales y se encuentran por nombre en el archivo que llama, en un módulo, un diccionario o un objeto.
3. `px.quit()` en `load` cierra sin fotogramas; cerrar la ventana no ejecuta `update`.
4. Un error del juego se propaga, cierra Pygame y deja `px.graphics` inutilizable hasta el siguiente `run`.
5. `is_down` refleja las teclas sostenidas; `keypressed` y `keyreleased` reciben nombres legibles (`tests/test_keyboard.py`). Ratón, orden de los avisos, foco y formas `circle` y `line` (`tests/test_mouse.py`).
6. Dibujo, colores, sprites, transparencia, fuentes y errores de recursos (`tests/test_graphics.py`); sonido, volumen, bucle y modo silencioso (`tests/test_audio.py`); mapas de mosaicos y niveles de Brinco (`tests/test_tilemap.py`); choques con el escenario y física de Brinco con distintos `dt` (`tests/test_tile_collision.py`); búsqueda de caminos, desempate fijo y rendimiento (`tests/test_pathfinding.py`); partículas, ajustes, límites, cámara y rendimiento (`tests/test_particles.py`); `printf` y `Rect.contains` (`tests/test_interface.py`) y los botones del borrador de Fortín (`tests/test_defense.py`).
7. El ejemplo mínimo, las reglas de Invasores y los pasos del tutorial (`tests/test_example.py`, `tests/test_invaders.py`, `tests/test_tutorial.py`).
8. Desde 0.4: mensajes de error (`tests/test_hints.py`), cada orden y opción del comando `pypex` (`tests/test_cli.py`) y el recorrido de referencia de los siete pasos (`tests/test_recorrido.py`).
9. Desde 0.5: escenas, orden de llamadas, pila, dibujo y errores (`tests/test_scene.py`), Fortín en escenas (`tests/test_defense.py`) y la guía y su ejemplo (`tests/test_guia_escenas.py`).
10. Desde 0.6 (revisión de la API, P10-04): `clear()` con el color de fondo, atributos de solo lectura, giro y escala en `draw`, `px.window`, `px.timer`, `textinput`, `wheelmoved` y `quit` (`tests/test_api_1_0.py`). La pantalla completa en un monitor real se comprobó a mano solo con el controlador `x11` de SDL en Linux.
11. Desde 0.6: `pypex export`, nombres, filtrado de archivos, tabla de bibliotecas y avisos (`tests/test_export.py`); con `PYPEX_PRUEBA_EXPORT=1`, la exportación real de Invasores y del ejemplo de escenas, que deben arrancar sin las variables de Python y llevar sus licencias (integración continua en Linux y Windows).

Las pruebas se ejecutan sin ventana real con `SDL_VIDEODRIVER=dummy`. La comprobación visual, la entrada física en Linux y toda la verificación de Windows siguen pendientes.
