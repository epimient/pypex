# PyPex frente a LÖVE: qué falta

**Estado:** informe del 15 de diciembre de 2026, actualizado el 24 de
diciembre para **PyPex 0.14.0** (acciones de `px.input` y cursores en 0.13;
`pypex mcp` y `pypex run --press` en 0.14), con los huecos que encontró la
[segunda auditoría](auditorias/2026-12-24.md).
Sirve para decidir qué añadir y para que quien venga de LÖVE sepa qué
encontrará y qué no. De sus prioridades salieron el bloque B de 0.7 (D-056 a
D-059: guardado, sistema, mandos, mezcla, recorte, grosor de línea e icono de
ventana), la física con pymunk de 0.8 (D-060) y la vibración (D-064).

## 1. Qué compara este informe

Compara los módulos y las capacidades del repositorio de LÖVE con los del motor
de este repositorio, no el rendimiento ni la calidad de cada implementación.

| Fuente | Qué se miró |
| --- | --- |
| [`love2d/love`](https://github.com/love2d/love), rama `main` | Los 21 directorios de `src/modules` |
| Última versión estable de LÖVE | 11.5, publicada el 3 de diciembre de 2023 ([notas](https://love2d.org/wiki/11.5)) |
| `src/pypex/` de este repositorio | Los 17 nombres públicos de `px` (en 0.6 eran 11) y el comando `pypex`; unas 6.500 líneas |
| [`docs/referencia-api.md`](referencia-api.md) | Lo que el motor documenta como API |

LÖVE es un marco de trabajo en marcha desde 2008, un binario que se instala
solo y juegos en Android, iOS y web. PyPex es un motor pequeño, en Python y
deliberadamente limitado: su plan de 1.0 deja fuera Studio, web, móviles,
física y ejecutable de un solo archivo (D-044). Los mandos también estaban
fuera y entraron en 0.7 (D-059); la física con pymunk llega en 0.8 y
`px.physics` en 0.11 (D-060 y D-072, [`fisica.md`](fisica.md)). Este informe no propone
convertir uno en el otro; mide la distancia para saber qué duele y cuándo.

## 2. Retrato de cada uno

| | LÖVE | PyPex |
| --- | --- | --- |
| Lenguaje del juego | Lua (LuaJIT) | Python 3.10+ |
| Motor por debajo | C++ con SDL2, OpenGL y Box2D | Python con `pygame-ce` (SDL2) |
| Módulos | 21 | 17 nombres públicos |
| Instalación | Un binario; el juego es una carpeta o un `.love` | `pip install pypex-engine` y el comando `pypex` |
| Plataformas | Windows, Linux, macOS, Android, iOS (y web con love.js) | Linux verificado; Windows con pruebas automáticas, sin prueba manual; macOS sin evaluar |
| Empaquetado | `.love`, ejecutable fusionado, APK | `pypex export` (desde 0.6): carpeta y `.zip` para Linux o Windows que se abren sin Python, con los avisos de licencia puestos |
| Ecosistema | Wiki, foro, StackOverflow, librerías (`anim8`, `bump`, `STI`, `hump`, `windfield`) | Documentación y tutoriales propios, en español |
| Herramientas | Ejecutar el juego | `new`, `run --watch/--stats/--profile/--headless/--screenshot/--seed/--press`, `doctor`, `export`, `mcp` (servidor para agentes de IA), errores con pistas |

## 3. Módulo por módulo

Estados: **completo** (cubre lo que un juego normal necesita), **parcial**
(hay una parte, falta otra), **falta** (no existe).

| Módulo de LÖVE | En PyPex | Estado | Nota |
| --- | --- | --- | --- |
| `love` (arranque y eventos) | `pypex.core` y `pypex._pygame` | Completo | Funciones `load/update/draw` con `px.run` |
| `love.graphics` | `pypex.graphics` | Parcial | Formas, texto, fuentes, sprites, quads, cámara, partículas, giro y escala; desde 0.7, modos de mezcla (`alpha`, `add`, `multiply`, `replace`), recorte y grosor de línea; desde 0.10, `polygon`, `ellipse`, `arc`, `points`, cámara con `rotate` y `scale`, y canvas; desde 0.11, teñir imágenes con `draw(..., color=)` (en LÖVE, con `setColor`). Faltan shaders, mesh, stencil, líneas suavizadas y estilos de unión de líneas |
| `love.font` | `px.graphics.new_font` | Parcial | Solo TTF; sin BMFont ni rasterizador de imágenes |
| `love.image` | `px.graphics.new_sprite` | Parcial | Carga imágenes; desde 0.10, `get_pixel` las lee y un canvas sirve para escribirlas. Sin `ImageData` con `set_pixel` |
| `love.audio` y `love.sound` | `pypex.audio` | Parcial | Fuente, volumen, bucle, pausa y duración; desde 0.10, música en streaming, paneo y tono; desde 0.13, bucles que cambian de tono mientras suenan. Sin filtros ni efectos, grabación, audio 3D, saltar a un punto (`seek`) ni varias músicas en streaming a la vez |
| `love.timer` | `pypex.timer` | Completo | `get_time`, `get_delta`, `get_fps` |
| `love.keyboard` | `pypex.keyboard` y `pypex.input` | Parcial | `is_down`, `keypressed`, `keyreleased`, texto; desde 0.13, acciones (`px.input`) que reúnen teclado, ratón y mando, con `actionpressed`. Sin repetición de teclas configurable |
| `love.mouse` | `pypex.mouse` | Parcial | Posición, botones, desde 0.8 ocultar el puntero (`set_visible`) y desde 0.10 atraparlo, modo relativo y `mousemoved`, y desde 0.13 cinco cursores del sistema (`set_cursor`). Sin cursor con imagen propia ni mover el puntero por código |
| `love.window` | `pypex.window` | Parcial | Título, tamaño, pantalla completa, desde 0.7 icono y tamaño de la pantalla (del primer monitor) y, desde 0.8, ventana ampliada y nítida (`set_scale`, parecido a `love.graphics.scale` con `highdpi`). Sin vsync, DPI del sistema ni elegir monitor |
| `love.math` | — | Cubierto | `math` y `random` de la biblioteca estándar; desde 0.10, `px.math.noise`. Sin vectores ni triangulación |
| `love.data` | — | Cubierto por Python | `hashlib`, `base64` y `zlib` |
| `love.filesystem` | `pypex.save` | Cubierto | Desde 0.7, `px.save` guarda en la carpeta del usuario de cada juego (JSON, escritura atómica); para lo demás, `pathlib` y `open` |
| `love.event` | `pypex.core` | Parcial | Eventos del sistema; sin eventos personalizados (`love.event.push`) |
| `love.thread` | — | Cubierto por Python | `threading`, sin integración con el motor |
| `love.joystick` | `pypex.gamepad` | Parcial | Desde 0.7: botones y ejes con los nombres estándar de SDL, avisos al pulsar, soltar, conectar y desconectar; probado con un mando de Switch; desde 0.10, vibración (`vibrate`, una sola intensidad para los dos motores). Sin joysticks que no son mandos, mapeos propios ni un motor de vibración por separado |
| `love.physics` | `pypex.physics` (extra `[physics]`) | Parcial | Desde 0.11: cuerpos, formas, choques, sensores, rayos, bisagras y cuerdas sobre pymunk ([`fisica.md`](fisica.md)); desde 0.12, muelles y motores. LÖVE usa Box2D. Faltan las uniones prismática, de rueda, soldadura, engranajes, poleas y la de arrastrar con el ratón, y filtros de choque más allá de `group`; se llega a ellas con pymunk desde `get_space()` |
| `love.touch` | — | **Falta** | Táctil |
| `love.video` | — | **Falta** | Theora |
| `love.system` | `pypex.system` | Parcial | Desde 0.7, `get_os` y `open_url`; desde 0.10, portapapeles. Sin batería (la vibración del mando está en `px.gamepad`); `os.cpu_count()` da los procesadores. `open_url` solo abre `http` y `https` a propósito, para que un juego no ejecute archivos |
| `love.sensor` | — | **Falta** | Acelerómetro y giroscopio |

Además, PyPex incluye cosas que LÖVE deja a las librerías:

| En PyPex | Equivalente en LÖVE |
| --- | --- |
| `px.scene` (desde 0.5) | `hump.gamestate` |
| `px.input` (desde 0.13) | `baton` |
| `px.tilemap` con consulta y colisión (desde 0.2) | `STI` y `bump` |
| `px.particles` (desde 0.3) | `love.graphics.newParticleSystem` |
| `px.Rect` con `overlaps` y `contains` | `bump` o comparaciones a mano |

## 4. Lo que falta y no tapa la biblioteca estándar

**Cerrados desde la primera versión del informe:**

| Hueco | Cerrado en | Coste real |
| --- | --- | --- |
| `pypex export` | 0.6.0 (D-054) | Diseño y exportación con avisos de licencia, probada en Linux y Windows en la integración continua |
| Mandos | 0.7.0 (D-059) | `gamepad.py`, 168 líneas (estimado: ~120) |
| Mezcla, recorte y grosor de línea | 0.7.0 (D-057) | Unas 130 líneas en `graphics.py` (estimado: ~150) |
| Carpeta de guardado y `system` básico | 0.7.0 (D-056) | `save.py` 139 y `system.py` 49 líneas (estimado: ~100) |
| Icono y tamaño de la pantalla | 0.7.0 (D-058) | Unas 30 líneas en `window.py` |
| Física, fase 1 (`pymunk` también al exportar) | 0.8.0 (D-060) | Sin API nueva: extra `[physics]`, avisos de licencia y guía |
| Ocultar el puntero y ventana ampliada nítida | 0.8.0 (D-061, D-062) | `set_visible` en `mouse.py` y `set_scale` en `window.py` |
| Vibración del mando | 0.10 (D-064) | `vibrate` en `gamepad.py`, 25 líneas (estimado: bajo); Noche de titanes la usa |
| Física, fase 2 (`px.physics`) | 0.11 (D-072) | `physics.py`, unas 470 líneas (estimado: 300–500) |
| Formas, `rotate`/`scale`, canvas y leer píxeles | 0.10 (D-065 a D-068) | Sin OpenGL, en `graphics.py`; Noche de titanes acerca la cámara y `examples/terreno` destruye el suelo con un canvas |
| Audio: streaming, paneo y tono | 0.10 (D-069) | En `audio.py`, sin numpy; Brinco tiene música y los golpes de Noche de titanes cambian de tono y de lado |
| Ruido, ratón atrapado y relativo, portapapeles | 0.10 (D-070) | `math.py` de unas 110 líneas y pocas más en `mouse.py` y `system.py`; `examples/cuevas` lo usa todo |

**Lo que sigue faltando:**

| Hueco | Qué impide | Coste aproximado | Prioridad |
| --- | --- | --- | --- |
| Repetición de teclas configurable | Recorrer menús y borrar texto dejando la tecla pulsada | Bajo: pygame-ce la trae | Media |
| Partículas más ricas | Rotación, aceleración, forma y emisores continuos, como en LÖVE | Medio | Media |
| Ventana: vsync, DPI, elegir monitor, ventana redimensionable o sin bordes | Ajustes finos y pantallas de alta densidad | Bajo, pero vsync en pygame-ce depende del sistema y no se puede garantizar (D-058) | Baja |
| `set_pixel`, cursor con imagen, mapeos de mando | Editar imágenes por código, cursores propios, mandos raros | Bajo cada uno | Baja |
| Audio: efectos, `seek`, varias músicas a la vez | Filtros, eco, saltar a un punto de la canción | Medio | Baja |
| Shaders | Distorsión, brillos, post-proceso | Alto: pasar a `pygame.OPENGL` y reescribir la presentación; 1.000+ líneas | Baja hasta que exista web o un juego que lo exija |
| Táctil, vídeo, sensores | Móvil y vídeo pregrabado | Alto y sin plataforma objetivo | Baja |

Los costes de lo que falta son estimaciones, no medidas de un trabajo hecho.
Las de 0.7 se quedaron cerca de lo real.

## 5. Lo que PyPex tiene y LÖVE no

- Un solo estilo de juego: funciones con nombres fijos, sin clases ni registro.
- `pypex doctor`: revisa el entorno, los recursos y arranca el juego 60
  fotogramas sin pantalla.
- `--headless`, `--screenshot` y `--seed`: pruebas automáticas y capturas
  reproducibles sin ventana.
- `--stats` y `--profile`: FPS, milisegundos y funciones que más consumen.
- `--press` (desde 0.14): juega pulsando teclas en fotogramas concretos, sin ventana.
- `pypex mcp` (desde 0.14): un agente de IA consulta la API instalada, revisa
  el juego, lo juega y ve una captura.
- `pypex export` pone solo los avisos de licencia de todo lo que lleva el
  juego, y se detiene si encuentra una biblioteca cuya licencia no conoce.
- Errores en español con nombres parecidos y la línea del juego.
- Tutoriales y documentación propios, en español, con nueve juegos completos
  (Invasores, Brinco, Fortín, Derribo, Noche de titanes, The Blood Hunt, Luciérnaga, Polvareda
  y Guardianes del Reino Antiguo),
  cada uno con su tutorial.

## 6. Qué se puede hacer hoy

| Tipo de juego | Con PyPex |
| --- | --- |
| Arcade, puzzle, cartas, roguelike de rejilla, defensa de torres | Completo |
| Plataformas e Invasores | Completo; hay ejemplos |
| Cualquier juego con mando | Completo desde 0.7; los nueve juegos de ejemplo se juegan con mando, y desde 0.10 el mando puede vibrar |
| Guardar partidas, récords u opciones | Completo desde 0.7 (`px.save`; Invasores guarda el récord) |
| Luces que brillan, sombras, paneles con recorte | Completo desde 0.7 (modos de mezcla y recorte) |
| Física, coches, cuerpos que ruedan | Completo desde 0.11 con `px.physics` ([guía](fisica.md)); antes, con `pymunk` directo |
| Juego con efectos de pantalla | Desde 0.10, minimapas, pantalla partida, zoom y terreno destructible con canvas; distorsiones y post-proceso, bloqueados por shaders |
| Publicar para cualquiera | Completo desde 0.6 en Linux y Windows (`pypex export`); falta jugar un exportado en un Windows real |
| Web | Aplazada por decisión del autor; D-078 documenta el prototipo. |
| Móvil | Bloqueado por táctil y empaquetado |

## 7. Prioridades propuestas

Las prioridades 1, 3, 4 y 5 de la primera versión ya están hechas
(`pypex export` en 0.6; mandos, mezcla, recorte, grosor, guardado y `system`
en 0.7), la física (0.8 y 0.11) y la vibración (0.10).
Quedan:

1. **Windows probado de verdad** (P10-08): las pruebas automáticas no sustituyen
   a abrir un juego en un PC.
2. **Repetición de teclas**: pequeña y útil en menús y al escribir.
3. **Vsync y partículas más ricas**: cuando un juego lo pida.
4. **Shaders, vídeo y táctil**: no antes de tener web o móvil.

El bloque C ([`diseno-bloque-c.md`](diseno-bloque-c.md)) está publicado en
0.10: formas (`polygon`, `ellipse`, `arc`, `points`), `rotate` y `scale`,
canvas, `get_pixel`, música en streaming, paneo y tono, ruido, ratón
atrapado y relativo, y portapapeles. Lo que queda sin OpenGL son ajustes
finos (vsync, `set_pixel`); los cursores del sistema llegaron en 0.13.

## 8. Cuándo revisar este informe

Cuando se añada o se quite un módulo público, cuando LÖVE publique una versión
estable nueva o cuando el plan de 1.0 cambie de alcance. La comparación se hizo
contra la rama `main` de LÖVE, así que algunas capacidades pueden no estar en la
11.5 estable.

## 9. Límites de este informe

- No mide rendimiento: LÖVE dibuja en GPU y PyPex en una superficie de SDL; no
  se comparó con los mismos juegos.
- No revisa función por función los 21 módulos: compara módulos y capacidades.
- Los costes en líneas son estimaciones, no trabajo medido.
- Solo se comprobó el lado de PyPex en Linux; los mandos, con un único mando
  (Rock Candy de Switch por USB). La vibración solo se probó con un mando
  simulado: falta sentirla en uno real.
