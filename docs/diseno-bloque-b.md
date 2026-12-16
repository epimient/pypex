# Diseño del bloque B: guardado, mandos, acabado gráfico y ventana

**Estado:** aprobado por el autor el 16/12/2026 (D-056 a D-059), implementado y publicado en 0.7.0. `px.gamepad` se probó con un mando real (Rock Candy de Switch por USB, Linux); falta uno de Xbox o PlayStation y Windows. Sale
de las prioridades de `docs/comparacion-love.md` (sección 7). Todo es
**nuevo y opcional**: un juego que no lo use no cambia. Cada función llevará
«desde 0.7» en la referencia y su decisión registrada.

Mismo estilo que el resto de PyPex: funciones con nombres en inglés,
mensajes en español, sin clases que heredar, y avisos con funciones del juego
(como `keypressed`).

## 1. Guardar partidas: `px.save`

Hoy cada juego tiene que inventar dónde guardar, y escribir junto a
`main.py` falla en un juego exportado (la carpeta puede no tener permiso de
escritura) o mezcla partidas de varias personas.

| Función | Qué hace |
| --- | --- |
| `px.save.write(name, data)` | Guarda `data` (números, textos, listas, diccionarios, `True`/`False`/`None`: lo que admite JSON) en el archivo `name` de la carpeta de guardado. Escribe a un archivo temporal y lo renombra: un corte de luz no deja la partida a medias. |
| `px.save.read(name, default=None)` | Devuelve lo guardado, o `default` si no existe. Un archivo dañado da un error en español que nombra el archivo. |
| `px.save.exists(name)` / `px.save.remove(name)` | Comprobar y borrar. |
| `px.save.get_folder()` | La carpeta, para mostrársela a quien juega. |

- **Dónde:** en Linux, `~/.local/share/<juego>/`; en Windows,
  `%APPDATA%\<juego>\`. `<juego>` sale del título de `px.run` (sin
  caracteres prohibidos en nombres de archivo).
- **En pruebas:** `pypex run --headless` y `pypex doctor` usan una carpeta
  temporal, para no tocar las partidas reales. La variable `PYPEX_SAVE_DIR`
  permite elegir otra.
- `name` es un nombre simple (`"partida"`, `"opciones.json"`): sin `/` ni
  `..`, para que un juego no escriba fuera de su carpeta.

## 2. Sistema: `px.system`

| Función | Qué hace |
| --- | --- |
| `px.system.get_os()` | `"linux"`, `"windows"` o `"macos"`. |
| `px.system.open_url(url)` | Abre una dirección `http`/`https` en el navegador (por ejemplo, la página del juego en itch.io). Otras direcciones → `ValueError`. |

## 3. Mandos: `px.gamepad`

Con los nombres estándar de SDL, que son los mismos en un mando de Xbox,
PlayStation o genérico: el botón de abajo es siempre `"a"`.

| Función o aviso | Qué hace |
| --- | --- |
| `px.gamepad.get_count()` | Mandos conectados. |
| `px.gamepad.is_down(button, gamepad=1)` | Como `px.keyboard.is_down`: `"a"`, `"b"`, `"x"`, `"y"`, `"start"`, `"back"`, `"leftshoulder"`, `"rightshoulder"`, `"dpup"`, `"dpdown"`, `"dpleft"`, `"dpright"`, `"leftstick"`, `"rightstick"`. |
| `px.gamepad.get_axis(axis, gamepad=1)` | `"leftx"`, `"lefty"`, `"rightx"`, `"righty"` de -1 a 1 (con una zona muerta de 0,15 para que el personaje no se mueva solo) y `"triggerleft"`, `"triggerright"` de 0 a 1. |
| `gamepadpressed(gamepad, button)` / `gamepadreleased(gamepad, button)` | Funciones del juego, como `keypressed`. |
| `gamepadadded(gamepad)` / `gamepadremoved(gamepad)` | Al conectar y desconectar. |

Los mandos se numeran desde 1, como los botones del ratón. Se apoya en el
módulo de mandos de pygame-ce (`pygame._sdl2.controller`), que pygame-ce
marca como experimental: si cambiara, el cambio quedaría dentro de PyPex.
**Requiere probarlo con un mando real** antes de publicarlo.

## 4. Acabado gráfico (en `px.graphics`)

| Función | Qué hace |
| --- | --- |
| `set_line_width(width)` / `get_line_width()` | Grosor en píxeles de `line`, `rectangle("line", …)` y `circle("line", …)`. Por defecto, 1. |
| `set_scissor(x, y, width, height)` / `set_scissor()` | Recorta todo lo que se dibuja a ese rectángulo de la pantalla; sin argumentos, quita el recorte. Para paneles con desplazamiento y minimapas. Se anula cada fotograma. |
| `set_blend_mode(mode)` / `get_blend_mode()` | `"alpha"` (por defecto), `"add"` (luces, fuego, disparos que brillan), `"multiply"` (sombras, oscurecer) y `"replace"`. Afecta a imágenes, formas y texto. Se anula cada fotograma. |

## 5. Ventana (en `px.window`)

| Función | Qué hace |
| --- | --- |
| `px.window.set_icon(path)` | El icono de la ventana y de la barra de tareas, desde una imagen del juego. |
| `px.window.get_desktop_size()` | Ancho y alto de la pantalla, para elegir un tamaño que quepa. |

Fuera de esta propuesta: vsync (en pygame-ce solo funciona con algunos modos
de ventana y no se puede garantizar) y varios monitores.

## Orden y pruebas

1. `px.save` y `px.system`.
2. Acabado gráfico y ventana.
3. `px.gamepad`, al final porque necesita un mando real para darlo por bueno.

Cada parte llevará pruebas sin pantalla (eventos de mando simulados,
píxeles dibujados con mezcla y recorte, archivos en una carpeta temporal),
su sección en la referencia, un ejemplo y su entrada en el registro de
cambios. Se publicaría como **0.7.0** antes de la 1.0; las personas que
prueben desde fuera ya lo tendrían.
