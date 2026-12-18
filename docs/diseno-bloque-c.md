# Diseño del bloque C: dibujo completo, canvas, audio, ruido y ratón

**Estado:** aprobado por el autor el 17/12/2026 («cumplamos con todo»), con
las propuestas de este documento como respuesta a las cuatro preguntas.
Completo: C1 a C5 hechas (D-065 a D-070), para 0.10. Sale
de [`comparacion-love.md`](comparacion-love.md): lo que falta para hacer casi
cualquier juego 2D **sin pasar a OpenGL**. Todo es **nuevo y opcional**: un
juego que no lo use no cambia. Iría en **0.10**, junto a la vibración del
mando (D-064); cada grupo lleva su decisión (D-065 a D-069 cuando se
aprueben) y «desde 0.10» en la referencia.

Mismo estilo que el resto de PyPex: funciones con nombres en inglés y
semántica de LÖVE, mensajes en español, sin clases que heredar, avisos con
funciones del juego. Los ángulos nuevos van en **radianes**, como `draw` y
como LÖVE (las partículas usan grados desde 0.3: esa diferencia queda
anotada y no se cambia antes de 1.0 sin su propia decisión).

## Qué queda fuera, y por qué

| Fuera | Motivo |
| --- | --- |
| Shaders | Exigen OpenGL y reescribir la presentación de cada fotograma (más de 1.000 líneas). Las luces y transiciones habituales salen con canvas y modos de mezcla. |
| Física propia (`px.physics`) | Ya decidida para 1.1 (D-060); hoy, `pymunk` directo. |
| Vectores (`Vec2`) | Python ya lo cubre: `math.hypot`, `math.atan2`, o `pygame.Vector2` para quien lo quiera. Una clase propia sería un tipo más que aprender. |
| Vsync y elegir monitor | Vsync en pygame-ce depende del sistema y no se puede garantizar (D-058). |
| Táctil, sensores, vídeo, web y móvil | Sin plataforma objetivo en 1.0 (D-044). |

## 1. Formas que faltan (en `px.graphics`)

| Función | Qué hace | En LÖVE |
| --- | --- | --- |
| `polygon(mode, vertices)` | Polígono con `mode` `"fill"` o `"line"`; `vertices` es una lista plana `[x1, y1, x2, y2, …]` o de pares `[(x1, y1), …]`, al menos tres puntos. | `love.graphics.polygon` |
| `ellipse(mode, x, y, radius_x, radius_y)` | Elipse con centro en `(x, y)`. | `love.graphics.ellipse` |
| `arc(mode, x, y, radius, start, end)` | Trozo de círculo de `start` a `end` en radianes; con `"fill"`, en forma de quesito (barras de carga circulares, conos de visión). | `love.graphics.arc` |
| `points(vertices)` | Un píxel del color actual en cada punto (estrellas, lluvia). | `love.graphics.points` |

Usan el color, el grosor de línea, la mezcla, el recorte y la escala de la
ventana como `rectangle` y `circle`. Coste: bajo (pygame-ce las trae; unas 80
líneas con sus comprobaciones). **Ejemplo:** Derribo dibuja los polígonos de
pymunk tal cual; un ejemplo nuevo pequeño, `examples/formas`.

## 2. Girar y ampliar el dibujo: `rotate`, `scale` y `inverse_transform_point`

Hoy solo hay `translate`. Con giro y escala se hace una **cámara con zoom**:

```python
def draw():
    px.graphics.push()
    px.graphics.translate(px.graphics.get_width() / 2, px.graphics.get_height() / 2)
    px.graphics.scale(zoom)             # más cerca o más lejos
    px.graphics.translate(-camera_x, -camera_y)
    draw_world()
    px.graphics.pop()
    draw_hud()                          # el marcador, sin zoom
```

| Función | Qué hace | En LÖVE |
| --- | --- | --- |
| `rotate(angle)` | Gira todo lo que se dibuje después, en radianes, en el sentido de las agujas del reloj. | `love.graphics.rotate` |
| `scale(sx, sy=None)` | Amplía o reduce lo que se dibuje después; `sy` por omisión es `sx`. Negativo voltea. 0 → `ValueError`. | `love.graphics.scale` |
| `inverse_transform_point(x, y)` | Pasa un punto de la pantalla (el ratón) a coordenadas del mundo con la transformación actual: hacer clic en un mundo con zoom. | `love.graphics.inverseTransformPoint` |
| `transform_point(x, y)` | Lo contrario: dónde cae en pantalla un punto del mundo. | `love.graphics.transformPoint` |

`push`, `pop` y `origin` guardan y restauran también el giro y la escala.

- **Cómo:** la posición actual pasa de un desplazamiento a una matriz afín.
  Sin giro, todo se dibuja como hoy (mismo resultado píxel a píxel, lo
  comprueban las pruebas existentes). Con giro, un rectángulo se dibuja como
  polígono, un círculo con escala desigual como elipse (y girado, como
  polígono), y sprites y texto con `pygame.transform.rotozoom`.
- **Límite que se documenta:** el recorte (`set_scissor`) sigue en
  coordenadas de pantalla, como en LÖVE.
- Coste: medio, unas 250 líneas; es el cambio más delicado del bloque
  porque toca todas las funciones de dibujo. **Ejemplo:** Noche de titanes
  aleja la cámara cuando los robots se separan y la acerca cuando están
  juntos.

## 3. Canvas: dibujar en una imagen

| Función | Qué hace | En LÖVE |
| --- | --- | --- |
| `new_canvas(width, height)` | Una imagen transparente donde dibujar, en píxeles del juego. | `love.graphics.newCanvas` |
| `set_canvas(canvas=None)` | Lo que se dibuje después va al canvas; sin argumento, vuelve a la pantalla. Al terminar `draw` se vuelve a la pantalla aunque se olvide. | `love.graphics.setCanvas` |
| `draw(canvas, x, y, …)` | Se dibuja como un sprite, con los mismos `angle`, `scale_x`… | `love.graphics.draw` |
| `canvas.clear(r=0, g=0, b=0, a=0)` | Lo vacía (transparente por omisión). | `Canvas:clear` vía `love.graphics.clear` |
| `canvas.get_width()`, `get_height()` | Su tamaño. | igual |

Para qué: minimapas, pantalla partida, luces (oscuridad en un canvas y luces
«recortadas» con la mezcla), rastros que no se borran, dibujar un nivel
grande una sola vez.

- **Con `set_scale`:** el canvas se crea a la escala de la ventana en ese
  momento, para que el texto y las formas se vean nítidos como en pantalla;
  sus coordenadas siguen en píxeles del juego. **Pregunta 1** abajo.
- Coste: bajo y medio, unas 120 líneas: la pantalla ya es una superficie, el
  canvas es otra a la que se redirige el dibujo.

## 4. Leer píxeles: `get_pixel`

| Función | Qué hace | En LÖVE |
| --- | --- | --- |
| `sprite.get_pixel(x, y)`, `canvas.get_pixel(x, y)` | El color `(r, g, b, a)` de 0 a 1 en ese punto, en píxeles de la imagen. Fuera → `ValueError`. | `ImageData:getPixel` |

No hace falta `set_pixel`: se borra o se pinta en un canvas con las formas
y la mezcla `"replace"` (color con `a` 0 = agujero). Con eso sale el
**terreno destructible**: el terreno es un canvas, una explosión dibuja un
círculo transparente y la colisión mira `get_pixel` bajo los pies.
Coste: bajo, unas 30 líneas. **Ejemplo:** `examples/terreno`, un cañón que
abre agujeros en el suelo.

## 5. Audio: música larga, paneo y tono

| Función | Qué hace | En LÖVE |
| --- | --- | --- |
| `new_source(path, kind="static")` | `"static"` como hoy (todo en memoria); `"stream"` lee el archivo a trozos: para la música. | `love.audio.newSource(path, type)` |
| `source.set_pan(pan)`, `get_pan()` | De -1 (izquierda) a 1 (derecha), 0 al centro. Se aplica al siguiente `play()`. | `Source:setPosition` en 2D |
| `source.set_pitch(pitch)`, `get_pitch()` | 1 normal; 2 una octava más agudo y más corto; 0,5 más grave y más largo. Entre 0,25 y 4. | `Source:setPitch` |

- **Streaming:** pygame-ce solo tiene **una** música a la vez
  (`pygame.mixer.music`). Tocar otra fuente `"stream"` para la anterior; se
  documenta. Las fuentes `"stream"` no admiten paneo ni tono.
- **Tono sin numpy:** comprobado con un prototipo el 17/12/2026 en Linux:
  remuestrear con `array` de la biblioteca estándar tarda 10–17 ms con un
  golpe de 0,7 s y unos 50 ms con 3 s estéreo. Por eso se calcula en
  `set_pitch`, no en `play`, y se guardan los tonos ya calculados de cada
  sonido (hasta 8). Remuestrear cambia también la duración, como en una
  cinta; es lo que hace LÖVE.
- **Pregunta 2** abajo: aleatorizar el tono en cada `play` (`0,9`–`1,1`) es
  lo habitual para que un golpe no suene repetido; con este coste hay que
  calcular los tonos de antemano.
- Coste: medio, unas 150 líneas. **Ejemplos:** Brinco con música de fondo en
  streaming (la música que se añada debe ser CC0 u original); Noche de
  titanes con golpes de tono variado y sonido a la izquierda o la derecha
  según dónde ocurren.

## 6. Ruido: `px.math.noise`

| Función | Qué hace | En LÖVE |
| --- | --- | --- |
| `px.math.noise(x, y=None, z=None)` | Ruido suave (simplex) de 0 a 1: dos puntos cercanos dan valores parecidos. Siempre el mismo valor para el mismo punto. | `love.math.noise` |

Para cuevas, islas y terrenos generados, nubes, temblor de cámara suave o
movimiento que no parece aleatorio. Para variar el mundo, se suma un número
a las coordenadas (como en LÖVE), no hay semilla.

- **Pregunta 3:** un módulo `px.math` para una sola función, por paridad
  con LÖVE, o `px.graphics`/`px.timer` no son su sitio y el módulo deja
  hueco para curvas de Bézier después.
- Coste: bajo, unas 100 líneas en Python puro. **Ejemplo:**
  `examples/cuevas`, un mapa de cuevas que cambia con una tecla.

## 7. Ratón atrapado y movimiento relativo; portapapeles

| Función o aviso | Qué hace | En LÖVE |
| --- | --- | --- |
| `px.mouse.set_grabbed(grabbed)`, `is_grabbed()` | El puntero no sale de la ventana. | `love.mouse.setGrabbed` |
| `px.mouse.set_relative_mode(enabled)`, `get_relative_mode()` | Puntero oculto y sin límites: solo importa cuánto se mueve (apuntar, girar la cámara). | `love.mouse.setRelativeMode` |
| `mousemoved(x, y, dx, dy)` | Función del juego nueva, al mover el ratón; `dx` y `dy` en píxeles del juego. | `love.mousemoved` |
| `px.system.get_clipboard_text()`, `set_clipboard_text(text)` | Copiar y pegar texto (códigos de nivel, nombres). | `love.system.getClipboardText` |

Coste: bajo, unas 80 líneas. Cada `run` empieza sin atrapar ni modo
relativo. **Ejemplo:** Fortín apunta con el ratón atrapado en pantalla
completa; un código de partida copiable si algún juego lo usa.

## Orden y coste

| Fase | Qué | Coste estimado | Riesgo |
| --- | --- | --- | --- |
| C1 | Formas (§1) | ~80 líneas | Bajo |
| C2 | `rotate`, `scale`, puntos transformados (§2) | ~250 | Medio: toca todo el dibujo |
| C3 | Canvas y `get_pixel` (§3, §4) | ~150 | Medio: interacción con `set_scale` |
| C4 | Audio (§5) | ~150 | Medio: tono y una sola música |
| C5 | Ruido, ratón y portapapeles (§6, §7) | ~180 | Bajo |

Unas 800 líneas en total, más pruebas, ejemplos y documentación. Son
estimaciones; las del bloque B salieron cerca de lo real. Cada fase se
publica en `main` con sus pruebas y su entrada en la bitácora; la 0.10 sale
cuando estén todas (o las que el autor elija).

## Cómo se prueba

- **Dibujo:** capturas sin pantalla (`--screenshot`) y pixeles concretos:
  un rectángulo girado 90° ocupa lo mismo que el original de lado, un
  polígono rellena su interior, sin giro el resultado es idéntico al de hoy.
- **Canvas:** lo dibujado en un canvas aparece al dibujar el canvas; con
  `set_scale(2)` el texto del canvas sale nítido.
- **Audio:** con el mezclador simulado, `set_pitch(2)` deja la mitad de
  muestras; `"stream"` usa `pygame.mixer.music`; paneo en el canal. Sin
  mezclador, todo sigue en modo silencioso.
- **Ruido:** valores en `[0, 1]`, iguales para el mismo punto, parecidos
  para puntos cercanos.
- **Ratón:** eventos simulados con `rel` dan `mousemoved` con `dx` y `dy` en
  píxeles del juego, también con `set_scale`.
- **A mano:** cada ejemplo nuevo, en Linux; Windows queda con P10-08.

## Preguntas para el autor

1. **Canvas con `set_scale`:** ¿nítido a la escala de la ventana (propuesta),
   o siempre en píxeles del juego, más pixelado pero más sencillo y como un
   sprite?
2. **Tono:** ¿basta con `set_pitch` (y el juego guarda dos o tres fuentes con
   tonos distintos), o añadir `play(pitch=…)` con unos tonos precalculados?
3. **`px.math`:** ¿módulo nuevo como en LÖVE (propuesta), o `noise` en otro
   sitio?
4. **Orden:** ¿todo el bloque para 0.10, o primero C1 y C2 (lo que más
   juegos necesitan) y el resto después?
