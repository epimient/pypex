# Registro de cambios

Todos los cambios visibles de PyPex, de la versión más reciente a la más
antigua. Sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y
la política de versiones del [contrato de la API](docs/contrato-api.md#política-de-versiones-desde-050-d-045).
El paquete se publica en PyPI como `pypex-engine`.

## [Sin publicar]

## [0.15.0] - 2026-12-24

Guardianes del Reino Antiguo y su tutorial de programación orientada a objetos,
repetición de teclas, puntero y cursor con imagen, partículas más ricas y los
arreglos de la segunda auditoría del motor.

### Añadido
- Guardianes del Reino Antiguo (`games/guardianes`), juego de ejemplo de
  combate por turnos escrito con clases: dos bandos de tres guardianes, contra
  la máquina o entre dos, con teclado o mando. Su documento de diseño explica
  cómo usa la programación orientada a objetos, con el diagrama de clases.
- `px.keyboard.set_key_repeat(enabled)` y `has_key_repeat()`: una tecla
  mantenida repite `keypressed`, para menús y texto (D-084).
- `px.mouse.set_position(x, y)` lleva el puntero a un punto del juego, y
  `px.mouse.set_cursor` acepta una imagen con su punta (D-085).
- Partículas: `end_size`, `end_color`, `spin`, `damping` y `rate`, con
  `set_position` y `set_rate`, para humo, fuego y estelas que salen solas
  (D-086).
- Tutorial de Guardianes: programación orientada a objetos con PyPex en seis
  pasos ejecutables (clases, propiedades, herencia y polimorfismo, composición,
  clase abstracta y una persona o la máquina con la misma interfaz).

### Cambiado
- Invasores: chispas al destruir un invasor y al perder una vida.
- Polvareda: el polvo crece, se aclara y gira, y el turbo deja humo.
- Guardianes: en la revancha empieza el bando que perdió, porque quien empieza
  tiene ventaja.
- Estos juegos y Fortín usan funciones de 0.15: necesitan esta versión.

### Corregido
- Guardianes: la palanca del mando no movía los menús, aunque el diseño lo
  prometía; ahora hace lo mismo que la cruceta.
- Fortín: al volver al ratón después de usar el mando, el puntero saltaba a
  donde se había dejado; ahora aparece donde estaba la flecha del mando.
- `px.input`: una acción con un nombre alternativo de tecla (`"enter"`,
  `"esc"`, `"="`…) no avisaba con `actionpressed` ni `actionreleased` si la
  tecla se pulsaba y soltaba en el mismo fotograma.
- Partículas: `new_particle_system`, `emit` y `update` rechazan `nan`,
  infinitos y tipos equivocados con errores en español; un canal de color que
  no es un número da `TypeError` y `update` con `dt` negativo, `ValueError`.
- `px.gamepad.vibrate` rechaza una duración infinita o `nan` con `ValueError`,
  también sin mando conectado.

## [0.14.0] - 2026-12-22

PyPex para agentes de IA, teclas simuladas en `pypex run` y los arreglos de la
primera auditoría del motor.

### Añadido
- `pypex mcp`: servidor MCP local para que un agente de IA consulte la API
  instalada, cree, revise y ejecute juegos y vea una captura (D-082).
- `pypex run --press tecla@N[+M]` simula teclas en fotogramas concretos, y la
  herramienta `run` del servidor MCP las acepta en `keys` (D-083).
- `pypex new` añade `AGENTS.md`, con instrucciones para agentes.
- Skills `pypex` y `pypex-ux-ui` en `skills/`, y la página
  [PyPex y la IA](docs/ia.md). La web publica `llms.txt` y `llms-full.txt`.

### Cambiado
- Interfaz de los ocho juegos de `games/`: controles de teclado y mando a la
  vista en la portada y en la pausa, marcadores con fondo propio y vidas y
  piedras dibujadas. Las reglas no cambian.
- Invasores, Brinco, Derribo, Luciérnaga y Polvareda tienen pausa (`Escape` o
  `Start`). Antes, `Escape` cerraba el juego o abandonaba la carrera.
- The Blood Hunt: Opciones desde la pausa, confirmación antes de perder la
  cacería y aviso permanente de salud crítica.
- Fortín: los menús se manejan también con flechas y `Enter`.

### Corregido
- `pypex export` borraba una carpeta o un `.zip` del usuario si se llamaban
  como la exportación; ahora solo sustituye una exportación anterior.
- Un texto, `None`, `nan` o infinito en una coordenada de dibujo da un error en
  español con el nombre del argumento, sin hacer más lento el dibujo normal.
- `TileMap.get`, `set`, `inside` y `cell_rect` rechazan casillas que no son
  enteros (antes `get(True, 0)` leía la casilla 1); `find_path` es el doble de
  rápido.
- `px.save` rechaza los nombres que Windows reserva (`aux`, `con`, `nul`…) y
  los que terminan en punto o espacio; `pypex export` les pone `_` delante.
- `Source.is_playing()` de un bucle con tono podía dar `False` un instante al
  pasar de un trozo al siguiente, aunque no se cortara el sonido; un juego que
  lo usara para volver a llamar a `play()` reiniciaba el bucle.
- Una errata en un objeto de PyPex (`world.new_body`) dice qué tiene y, si es
  una función del módulo, cómo llamarla.
- `px.scene`: una escena creada con una clase podía quedarse sin `load()` si
  Python reutilizaba la identidad de otra ya borrada.
- `px.run(game=objeto)` busca imágenes, sonidos y mapas en la carpeta del
  archivo donde está escrita la clase, no en la carpeta actual.
- `pypex doctor` ya no dice que el juego «no hará nada» cuando se pasa con
  `game=`.

## [0.13.0] - 2026-12-20

Acciones de entrada, grupos de choque y tono de bucles en tiempo real.
La exportación web se aplazó por decisión del autor (D-081).

### Añadido
- `group=` en las formas de `px.physics` (D-076): las del mismo grupo no
  chocan entre sí. Polvareda lo usa: todas las motos comparten mundo y pista.
- `set_pitch` en un sonido en bucle cambia el tono mientras suena (D-077), y
  se puede llamar en cada fotograma. El motor de Polvareda es ahora una sola
  grabación que sube de vueltas.
- `px.input` (D-079): una acción puede reunir teclado, ratón y mando;
  `actionpressed` y `actionreleased` funcionan también en escenas.
- `world.raycast(..., ignore_group=)` para omitir las formas de un grupo y
  `px.mouse.set_cursor(name)` para usar cursores del sistema (D-080).

### Cambiado

## [0.12.0] - 2026-12-20

Muelles y motores en `px.physics`, imágenes por el centro y un juego de
carreras de motos, Polvareda, con su tutorial. Un juego de 0.11 funciona sin
cambios.

### Añadido
- `px.graphics.draw(..., centered=True)` coloca y gira una imagen, o su
  recorte, por el centro (D-074).
- Muelles y motores en `px.physics` (D-075): `new_spring_joint`, por
  frecuencia y amortiguación, y `set_motor` en las bisagras.
- Juego nuevo: **Polvareda** (`games/motocross`), carreras de motos con
  suspensión, troncos que saltar, turbo que se carga con volteretas y
  aterrizajes limpios, tres circuitos y tres rivales. Teclado o mando.
- Tutorial de Polvareda (`docs/tutorial/polvareda.md`) en 6 pasos, con cuatro
  programas en `examples/tutorial_polvareda/`.

### Corregido
- `px.physics`: destruir una unión y después uno de sus cuerpos cerraba el
  juego con `AssertionError` de pymunk.
- `px.graphics.draw(..., color=)` ya no vuelve a teñir la imagen en cada
  fotograma: cada imagen recuerda sus 8 últimos colores.

## [0.11.0] - 2026-12-20

Física con `px.physics`, imágenes teñidas y un pinball, Luciérnaga. Un juego
de 0.10 funciona sin cambios.

### Añadido
- Tutorial de The Blood Hunt (`docs/tutorial/blood.md`) en 8 pasos, con
  seis programas en `examples/tutorial_blood/`: cámara, horda sin fin,
  espada y ballesta, rachas, mejoras y la noche con canvas y luces.
- Física con `px.physics` (D-072), con el extra `[physics]`: mundos, cuerpos,
  círculos, rectángulos, polígonos y líneas, choques con
  `world.set_callbacks`, sensores, rayos, bisagras, cuerdas y `debug_draw`.
  La guía [Física](docs/fisica.md) y `examples/fisica` lo usan. Los juegos
  que manejan pymunk directamente no cambian.
- `px.graphics.draw(..., color=(r, g, b, a))` tiñe una imagen o la hace
  transparente (D-073). `set_color` sigue sin cambiar las imágenes.
- Tutorial de Luciérnaga (`docs/tutorial/luciernaga.md`) en 6 pasos, con
  cuatro programas en `examples/tutorial_luciernaga/`.
- Juego nuevo: **Luciérnaga** (`games/pinball`), un pinball en un jardín de
  noche hecho con `px.physics`: hojas por palas, setas que rebotan, flores que
  se abren, varias luciérnagas a la vez y récord. Teclado, ratón o mando.

### Corregido
- `pypex export` se detenía en Linux si el juego importaba `uuid`, `ctypes`,
  `sqlite3` o, con algunos Python, `decimal`. Ahora conoce las licencias de
  libuuid, libffi, SQLite y libmpdec y añade sus avisos.
- `pypex export` ya no arrastra GNU Readline (GPL), que los juegos no usan:
  `pdb`, `cmd` y `asyncio` hacían fallar la exportación por ella.

## [0.10.0] - 2026-12-18

Bloque C: formas, cámara con zoom y giro, canvas, audio en streaming con
paneo y tono, ruido, ratón atrapado y relativo, portapapeles y vibración del
mando. Y un juego más grande, sin tutorial: The Blood Hunt.

### Cambiado
- `px.graphics.translate` con `nan` o `inf` da `ValueError` (antes dibujaba
  fuera de la pantalla sin avisar).

### Corregido
- Dibujar en modo `"add"` una imagen sin canal alfa (un PNG guardado opaco)
  cerraba el juego con `ValueError` de `premul_alpha`. Ahora se suma tal cual,
  en la ventana y en un canvas.

### Añadido
- Juego nuevo: **The Blood Hunt** (`games/blood`), supervivencia contra hordas
  infinitas con espada y ballesta, rachas, Luna de Sangre, mejoras y Salón de
  los Cazadores. Usa el canvas, los modos de mezcla y `set_pitch`/`set_pan` de 0.10.
  Las figuras se animan con 112 tiras de fotogramas en ocho direcciones
  (cinco dibujadas y tres volteadas); se juega con teclado y ratón o entero
  con mando, y `F11` u Opciones ponen la pantalla completa.
- Formas nuevas: `px.graphics.polygon`, `ellipse`, `arc` y `points`
  (D-065), y el ejemplo `examples/formas`.
- Cámara con zoom y giro: `px.graphics.rotate`, `scale`,
  `transform_point` e `inverse_transform_point` (D-066); `push`, `pop` y
  `origin` guardan también el giro y la escala. Noche de titanes acerca la
  cámara cuando los robots están juntos (se quita con TEMBLOR).
- Canvas: `px.graphics.new_canvas`, `set_canvas` y `get_canvas` (D-067)
  para dibujar en una imagen; `get_pixel` en sprites y canvas (D-068). El
  ejemplo `examples/terreno` abre agujeros en el suelo.
- Ruido, ratón y portapapeles (D-070): `px.math.noise(x, y, z)`,
  `px.mouse.set_grabbed`, `px.mouse.set_relative_mode`, la función
  `mousemoved(x, y, dx, dy)` y `px.system.get_clipboard_text` /
  `set_clipboard_text`. Ejemplo nuevo `examples/cuevas`: cuevas generadas
  con ruido, que se arrastran con el botón derecho y se comparten copiando
  su código.
- Audio (D-069): música larga en streaming con
  `px.audio.new_source(path, "stream")`, y `set_pan`/`set_pitch` en cada
  sonido. Brinco tiene música de fondo original (`sounds/music.wav`, 16 s
  que se repiten); en Noche de titanes los golpes cambian de tono y suenan
  del lado donde ocurren.
- `px.gamepad.vibrate(strength, duration, gamepad=1)` hace vibrar el mando
  (D-064). Noche de titanes lo usa: el mando de quien recibe un golpe fuerte
  vibra, y más fuerte al perder una vida.

## [0.9.1] - 2026-12-17

Noche de titanes, más completo: arenas, marcador y menús nuevos, y golpes
de cómic. El motor no cambia.

### Añadido
- Noche de titanes tiene tres arenas, que se eligen en el menú o al azar:
  Desguace, Azotea (con un andamio que va y viene y lleva a quien esté
  encima) y Fundición (con chorros de vapor que avisan y lanzan hacia
  arriba). El menú enseña de fondo la arena elegida.
- Noche de titanes: marcador nuevo (una tarjeta por jugador con retrato,
  «J1», «J2» o «CPU», vidas, objeto, porcentaje con sombra y «¡PODER
  LISTO!»), menú con la opción marcada y una frase de ayuda, indicaciones
  con las teclas y botones dibujados en cada pantalla, y «Cómo se juega» en
  cuatro páginas en lugar de la lista de controles.
- Noche de titanes: los golpes suenan a metal (`punch.wav` y `smash.wav`
  regenerados con un golpe de chapa que resuena) y sueltan chispas que
  saltan hacia donde va el golpe, caen en arco y brillan, con un destello
  blanco en el punto del impacto.
- Noche de titanes: onomatopeyas de cómic en cada golpe y presentación del
  poder (el titán en grande con el nombre del poder y una frase suya, medio
  segundo de pausa), que se puede quitar en el menú.

### Corregido
- Noche de titanes: con la presentación, la descarga de Voltio podía
  dibujarse con radio 0 y cerrar el juego con un error.

## [0.9.0] - 2026-12-16

Un quinto juego de ejemplo, Noche de titanes, con su tutorial, y errores de
tipo más coherentes.

### Añadido
- Noche de titanes (`games/robots`), quinto juego de ejemplo: lucha en
  plataformas para una o dos personas en el mismo PC, con teclado o mando, y
  un rival que maneja la máquina, en tres niveles de dificultad. Cada golpe
  sube el porcentaje de daño y, cuanto más alto, más lejos sale volando el
  rival; gana el último con vidas. Cuatro titanes con su poder (Tuerca,
  Voltio, Yunque y Hélice) que se eligen antes de pelear, objetos que caen
  del cielo (espada, pistola láser y bomba), portada, menús, pausa y opción
  para quitar el temblor de pantalla. Imágenes y sonidos originales (CC0).
  Tiene página en la web («Juego: Noche de titanes») y tarjeta en la
  portada, con captura hecha por `web/capturas.py`.
- Tutorial de Noche de titanes (`docs/tutorial/titanes.md`), en 8 pasos:
  moverse y plataformas finas, golpes y porcentaje, vidas, la máquina,
  titanes con poderes, sensación de golpe, menús y mando, y exportar. Los
  pasos 1 a 5 son programas en `examples/tutorial_titanes/`, probados por
  `tests/test_tutorial_titanes.py`.

### Cambiado
- Un argumento del tipo equivocado produce siempre `TypeError`; antes, en
  algunas funciones, `ValueError` (D-063). `Source.set_looping` exige `True`
  o `False`. Un juego correcto no cambia.

### Corregido
- `px.window.set_size` con la ventana ampliada comprueba que la ventana nueva
  quepa en la pantalla y, si no, baja la escala como `set_scale`.

## [0.8.0] - 2026-12-16

Física con pymunk y Derribo, ventana ampliada y nítida, y los juegos de
ejemplo con mando y pantalla completa.

### Añadido
- Invasores guarda el récord con `px.save`.
- Los tres juegos de ejemplo se juegan también con mando: palanca o cruceta
  y `A` en Invasores y Brinco; en Fortín, un cursor que se mueve con la
  palanca, `A`/`B` como clics y atajos en `X`, `Y`, `L`, `R` y `Start`.
- `px.window.set_scale` y `get_scale` (D-062): ventana ampliada sin cambiar
  las coordenadas del juego; texto y formas nítidos, imágenes con el píxel
  limpio. Invasores, Brinco y Fortín se abren al doble (1280×960) si la
  pantalla lo permite.
- Los cuatro juegos de ejemplo ponen y quitan la pantalla completa con `F11`.
- `px.mouse.set_visible` e `is_visible` (D-061): ocultar el puntero del
  sistema. Fortín lo oculta mientras se juega con mando.
- Física con pymunk (D-060): extra opcional `pip install "pypex-engine[physics]"`,
  guía «Física con pymunk» y ejemplo `examples/fisica`. `pypex export`
  reconoce pymunk y añade los avisos de pymunk, Chipmunk2D, cffi y libffi.
- Derribo (`games/demolition`), cuarto juego de ejemplo: una honda, torres de
  cajas y dianas que se rompen con un golpe fuerte, hecho con pymunk. Con
  sonido, control con mando (palanca y `A`) y su tutorial de 6 pasos,
  «Tutorial: Derribo».

### Comprobado
- El autor probó `F11` en su monitor (1920×1080, Linux) con la ventana al
  doble: la pantalla completa se ve bien.
- Falta jugar Derribo con mando real y ver el puntero de Fortín con mando
  fuera de las pruebas; Windows, a mano, sigue pendiente (P10-08).

## [0.7.0] - 2026-12-16

Guardar partidas, mandos y acabado gráfico, y la web de la documentación.

### Añadido
- Web con toda la documentación: <https://epimient.github.io/pypex/>.
- Guía «Pasar de 0.5 a 1.0» (`docs/cambios-1.0.md`): qué revisar en un
  juego de 0.5, sobre todo si tenía funciones propias llamadas `quit`,
  `textinput` o `wheelmoved`.
- Instrucciones para probar PyPex desde cero (`docs/prueba-externa.md`) y
  plantilla de informe en GitHub.
- `px.save`: guardar partidas y opciones en la carpeta del usuario (D-056).
- `px.system`: `get_os` y `open_url` (D-056).
- `px.gamepad` y las funciones `gamepadpressed`, `gamepadreleased`,
  `gamepadadded` y `gamepadremoved` (D-059).
- `px.graphics`: `set_line_width`, `set_scissor` y `set_blend_mode`, con
  sus `get_` (D-057).
- `px.window`: `set_icon` y `get_desktop_size` (D-058).
- Ejemplo `examples/mandos`: probador de mandos y modos de mezcla.

### Comprobado
- Mando real: PDP Rock Candy de Switch por USB, en Linux. Falta un mando de
  Xbox o PlayStation y Windows.

## [0.6.0] - 2026-12-15

Compartir el juego: `pypex export` y lo que faltaba para un juego completo.

### Añadido
- Plan de trabajo de la 1.0 (`docs/plan-1.0.md`) y política de versiones.
- `px.window`: pantalla completa (sin deformar el juego), título y tamaño
  de la ventana con el juego en marcha.
- `px.timer`: `get_time()`, `get_delta()` y `get_fps()`.
- `px.graphics.draw` gira y escala: `angle`, `scale_x`, `scale_y`,
  `origin_x` y `origin_y`.
- `pypex export`: convierte el juego en una carpeta (y un `.zip`) que se
  abre sin instalar Python, con los avisos de licencia de todo lo que lleva.
  Se instala con `pip install "pypex-engine[export]"`. Guía paso a paso
  hasta itch.io en `docs/publica-tu-juego.md`.
- Funciones del juego `textinput(text)` para escribir, `wheelmoved(x, y)`
  para la rueda del ratón y `quit()` para guardar o impedir el cierre.

### Cambiado
- `px.graphics.clear()` sin argumentos limpia con el color de fondo, no con
  negro.
- `width`, `height` y `path` de las imágenes, `size` y `path` de las fuentes
  y los campos de los recortes son de solo lectura: asignarlos da un error
  que explica qué hacer (antes no daba error, pero tampoco cambiaba nada).
- Los constructores de `Sprite`, `Font`, `Quad`, `Source`, `TileMap` y `Hit`
  no forman parte de la API: se crean con `new_sprite`, `new_font`, etc.

## [0.5.0] - 2026-12-13

Primera versión publicada. Reúne todo lo construido de 0.1 a 0.5.

### Añadido
- **Núcleo (0.1):** `px.run` con `load`, `update(dt)` y `draw`; teclado
  (`px.keyboard.is_down`, `keypressed`, `keyreleased`); imágenes, formas,
  texto y colores (`px.graphics`); choques rectangulares (`px.Rect`).
- **Mecánicas (0.2):** sonido y música (`px.audio`); mapas de mosaicos con
  choques (`px.tilemap`); cámara (`translate`, `push`, `pop`); animaciones
  por fotogramas (`new_quad`).
- **Sistemas (0.3):** ratón (`px.mouse`, `mousepressed`, `mousereleased`);
  círculos y líneas; búsqueda de caminos en mapas (`find_path`); partículas;
  `printf` con ajuste de línea.
- **Herramientas (0.4):** comando `pypex` (`new`, `run`, `doctor`,
  `version`); `pypex run` con `--watch`, `--stats`, `--profile`,
  `--headless`, `--frames`, `--screenshot` y `--seed`; errores en español que
  señalan la línea del juego y sugieren nombres parecidos.
- **Estructura (0.5):** escenas opcionales (`px.scene.switch`, `push`, `pop`,
  `current`) con `enter`, `leave`, `pause` y `resume`.
- Fuente por defecto incluida: Noto Sans Bold (OFL-1.1).
- Pruebas automáticas en Linux y Windows con Python 3.10 a 3.14.

### Corregido antes de publicar
- En Windows, los mensajes de recurso no encontrado mostraban las rutas con
  las barras invertidas duplicadas (`C:\\Users\\…`); ahora salen tal cual.
  La sugerencia «¿Quisiste decir…?» usa siempre `/`, que también vale en
  Windows.

### Licencia
- Motor MPL-2.0; plantilla de `pypex new` 0BSD. Los juegos eligen su
  licencia.

[Sin publicar]: #
[0.15.0]: https://pypi.org/project/pypex-engine/0.15.0/
[0.14.0]: https://pypi.org/project/pypex-engine/0.14.0/
[0.13.0]: https://pypi.org/project/pypex-engine/0.13.0/
[0.12.0]: https://pypi.org/project/pypex-engine/0.12.0/
[0.11.0]: https://pypi.org/project/pypex-engine/0.11.0/
[0.10.0]: https://pypi.org/project/pypex-engine/0.10.0/
[0.9.1]: https://pypi.org/project/pypex-engine/0.9.1/
[0.9.0]: https://pypi.org/project/pypex-engine/0.9.0/
[0.8.0]: https://pypi.org/project/pypex-engine/0.8.0/
[0.7.0]: https://pypi.org/project/pypex-engine/0.7.0/
[0.6.0]: https://pypi.org/project/pypex-engine/0.6.0/
[0.5.0]: https://pypi.org/project/pypex-engine/0.5.0/
