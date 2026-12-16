# Revisión final de la API antes de 1.0

**Tarea:** P10-04. **Fecha:** 13 de diciembre de 2026. **Estado:** el autor
aprobó los tres cambios de la sección 3 y las cinco carencias de la sección 4,
y se aplicaron en 0.6 (D-049 a D-053). Las pruebas están en
`tests/test_api_1_0.py`.

Se revisó cada nombre público según la política de D-045 (los `__all__`, los
métodos de los objetos, las funciones del juego y el comando `pypex`). Se
comprobó con cuatro preguntas:

1. ¿El nombre y el orden de los parámetros siguen a LÖVE?
2. ¿Es coherente con el resto de PyPex?
3. ¿Los errores siguen la regla común: `TypeError` si el tipo es malo,
   `ValueError` si el valor está fuera de rango, `FileNotFoundError` si falta
   un archivo, `RuntimeError` fuera de `px.run`?
4. ¿Se puede ampliar después sin romper nada?

**Resultado:** la API está en buen estado para congelarla. Hay **3 cambios
pequeños** que conviene hacer antes de 1.0, porque después costarían una
obsolescencia. Hay además **5 carencias**: se pueden añadir en 1.x sin romper
nada, pero algunas pesan para el criterio de 1.0 («publicar un juego»).

## 1. Lo que se mantiene

| Módulo | Nombres | Veredicto |
| --- | --- | --- |
| `pypex` | `run(title, width, height, *, game, root)`, `quit()` | Se mantiene. Como `love.window`/`love.event.quit`; `game` y `root` solo por nombre. |
| Funciones del juego | `load`, `update(dt)`, `draw`, `keypressed(key)`, `keyreleased(key)`, `mousepressed(x, y, button)`, `mousereleased(x, y, button)` | Se mantienen: mismos nombres y parámetros que LÖVE. |
| `px.graphics` | `draw`, `rectangle`, `circle`, `line`, `print`, `printf`, `set_color`, `set_background_color`, `new_sprite`, `new_font`, `set_font`, `new_quad`, `new_particle_system`, `translate`, `push`, `pop`, `origin`, `get_width`, `get_height`, `get_surface` | Se mantienen. Orden de parámetros como LÖVE (`printf(text, x, y, limit, align)`, `rectangle(mode, x, y, w, h)`); colores de 0 a 1; `draw` deja `quad` y `flip_x` solo por nombre, así que se pueden añadir más opciones sin romper. |
| `px.keyboard` | `is_down(*keys)` | Se mantiene. |
| `px.mouse` | `get_position`, `get_x`, `get_y`, `is_down(*buttons)` | Se mantiene; botones 1, 2 y 3 como LÖVE. |
| `px.audio` | `new_source`, `set_volume`, `get_volume`, `stop`, `is_available`; `Source.play`, `pause`, `stop`, `set_looping`, `is_looping`, `set_volume`, `get_volume`, `is_playing`, `get_duration` | Se mantiene: los mismos métodos que `Source` de LÖVE. |
| `px.tilemap` | `load`, `from_text`; `TileMap.get`, `set`, `inside`, `find`, `cell_at`, `cell_rect`, `cells_in`, `move`, `find_path`, `draw`, `width`, `height`, `pixel_width`, `pixel_height`; `Hit` | Se mantiene. `width` y `height` cuentan casillas, como en Tiled y en la librería STI de LÖVE; los píxeles van en `pixel_width` y `pixel_height`. Ningún juego usa `width` de un mapa. `solid` es siempre un texto con los caracteres que bloquean (`"#T"`), igual en `move` y `find_path`. |
| `px.scene` | `switch`, `push`, `pop`, `current` | Se mantiene (D-039, nombres de `hump.gamestate`). |
| `px.Rect` | `x`, `y`, `width`, `height`, `left`, `right`, `top`, `bottom`, `overlaps`, `contains`, `copy`, `as_tuple` | Se mantiene. |
| Partículas | `emit(count, x, y)`, `update(dt)`, `count()`, `clear()` | Se mantiene. |
| Comando | `pypex new`, `run` y sus opciones, `doctor`, `version` | Se mantiene (D-036); `export` se añade en P10-06. |

Los errores siguen la regla común en todos los módulos; no hay excepciones
propias que mantener.

## 2. Aclaraciones para el contrato (no cambian código)

- **Las clases `Sprite`, `Font`, `Quad`, `Source`, `TileMap` y `Hit` se
  exportan para `isinstance` y las anotaciones de tipo; sus constructores
  no son API.** Se crean con `new_sprite`, `new_font`, `new_quad`,
  `new_source`, `load` y `from_text`. Sus constructores reciben objetos de
  pygame y podrían cambiar. `Rect` sí se crea directamente.

## 3. Cambios propuestos antes de 1.0

| ID | Cambio | Por qué | A quién afecta |
| --- | --- | --- | --- |
| C1 | `graphics.clear()` **sin argumentos** limpia con el color de fondo (`set_background_color`), no con negro. Con argumentos, igual que ahora. | Así funciona `love.graphics.clear()`, y es lo esperable: hoy `clear()` en un juego con fondo azul pinta de negro. | A quien llame a `clear()` sin argumentos y con otro fondo. Ningún juego ni ejemplo lo hace. |
| C2 | `width`, `height` y `path` de `Sprite`; `size` y `path` de `Font`; y `x`, `y`, `width`, `height` de `Quad` pasan a ser **de solo lectura**. | Hoy `sprite.width = 64` no da error pero tampoco escala la imagen: engaña. Con el cambio, asignarlos da un `AttributeError` que explica qué hacer. | A quien los asigne, lo que nunca funcionó. Leerlos no cambia. |
| C3 | Aclaración de la sección 2 en el contrato y en la referencia. | Que nadie dependa de constructores que pueden cambiar. | Nadie. |

## 4. Carencias (se pueden añadir en 1.x sin romper nada)

Ordenadas por lo que pesan para «publicar un juego»:

| ID | Qué falta | Equivalente en LÖVE | Propuesta |
| --- | --- | --- | --- |
| F1 | **Pantalla completa** y cambiar título o tamaño de la ventana durante el juego | `love.window.setFullscreen`, `setTitle`, `setMode` | Antes de 1.0: casi todo juego publicado ofrece pantalla completa. Módulo `px.window` pequeño. |
| F2 | **Rotar y escalar imágenes** al dibujar | `draw(img, x, y, r, sx, sy, ox, oy)` | Antes de 1.0: parámetros por nombre `angle`, `scale_x`, `scale_y`, `origin_x`, `origin_y` en `draw`. Sin rotar no se puede hacer, por ejemplo, una torre que apunta o un asteroide que gira. |
| F3 | FPS y tiempo desde el inicio | `love.timer.getFPS`, `getTime` | En 1.x (`px.timer`); hoy basta `--stats` y sumar `dt`. |
| F4 | Escribir texto (nombres, chat) y la rueda del ratón | `love.textinput(text)`, `love.wheelmoved(x, y)` | En 1.x: dos funciones nuevas del juego. |
| F5 | Aviso al cerrar, para guardar | `love.quit()` | En 1.x: función `quit` del juego (hoy se puede guardar en `keypressed`). |

Ninguna de las cinco obliga a cambiar lo que ya existe: por eso no
bloquean congelar la API.

## 5. Segunda pasada: lo añadido desde 0.6 (16/12/2026)

La revisión de arriba es anterior a 0.6. Desde entonces entraron `px.window`,
`px.timer`, `px.save`, `px.gamepad`, `px.system`, mezcla, recorte y grosor de
línea, `set_scale`, `set_visible` y las funciones del juego `textinput`,
`wheelmoved`, `quit` y `gamepad*`. Se pasaron por las mismas cuatro
preguntas, y además se llamó a cada función pública con datos malos (tipo
equivocado y valor fuera de rango, dentro y fuera de `px.run`).

**Nombres:** siguen a LÖVE donde existe equivalente (`get_fps`, `get_time`,
`get_delta`, `set_fullscreen`, `get_desktop_size`, `set_blend_mode`,
`set_scissor`, `set_line_width`, `set_visible`, `get_os`, `open_url`). Los
mandos usan funciones con número de mando en vez de objetos `Joystick`, por
D-059. Ningún nombre se cambia.

**Errores:** la regla de la pregunta 3 **no** se cumplía en todos los módulos,
como decía la sección 1. Doce casos daban `ValueError` con un tipo malo y
`Source.set_looping` aceptaba cualquier valor. Corregido en D-063, con la
regla escrita en el contrato y `tests/test_errores_api.py`.

**Carencias que se pueden añadir en 1.x sin romper nada:** `get_color`,
`get_background_color`, `get_font` y `get_scissor` (LÖVE los tiene; hoy
`set_font` devuelve la fuente anterior). `get_line_width` devuelve un entero
aunque `set_line_width` acepte decimales; está documentado y se mantiene.
