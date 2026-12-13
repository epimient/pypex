# Herramientas de PyPex 0.4 — diseño del flujo de trabajo

**Estado:** aprobado por el usuario el 13 de diciembre de 2026, con las cuatro
propuestas de la sección 9 (D-036 y D-037). Implementado en 0.4; lo que cambió
al implementarlo está en la sección 12. El comportamiento exacto está en el
[contrato](contrato-api.md#comando-pypex-desde-04-d-036).

## 1. Objetivo

En 0.2 y 0.3 un juego decidió qué necesitaba el motor. En 0.4 el «juego de
referencia» es **una persona haciendo su primer juego**: lo que tiene que
teclear, lo que ve cuando se equivoca y cómo mejora su juego poco a poco. Lo
que ese recorrido no necesite no entra en 0.4.

Criterio del [plan maestro](../PLAN_MAESTRO_PYPEX.md): **crear, ejecutar y
diagnosticar un proyecto sigue una guía y comandos estables.**

Se mantiene la filosofía de LÖVE (D-022): el juego sigue siendo un `main.py`
con `load`, `update(dt)` y `draw`, y `python main.py` sigue funcionando. Las
herramientas ayudan; no son obligatorias.

## 2. Evidencia: lo que hoy sale mal

Comprobado el 12 de diciembre de 2026 con PyPex 0.3 en Linux:

| Error de principiante | Qué ocurre hoy | Qué debería ocurrir |
| --- | --- | --- |
| `def updte(dt):` (nombre mal escrito) | La ventana se abre y no pasa nada. Ningún aviso. | Aviso: «`updte` se parece a `update`; PyPex no la llamará». |
| `def update():` (sin `dt`) | `TypeError: update() takes 0 positional arguments but 1 was given`, señalando `core.py` del motor. | Error en español antes de abrir la ventana: «`update` debe recibir `dt`: `def update(dt):`», con el archivo y la línea del juego. |
| `new_sprite("assets/gras.png")` | Mensaje en español con la ruta, pero sin sugerencia; la traza acaba dentro del motor. | Lo mismo, más «¿Quisiste decir `assets/grass.png`?» y la línea del juego donde se pidió. |
| Olvidar `px.run()` | El programa termina sin abrir ventana ni decir nada. | `pypex run` y `pypex doctor` lo detectan y dicen qué añadir. |
| `ModuleNotFoundError: No module named 'pypex'` | Error de Python; el tutorial explica que falta activar el entorno. | `pypex doctor` comprueba el entorno; la guía de inicio lo explica con el comando exacto. |

Y lo que necesitó el propio desarrollo de 0.2 y 0.3: unos diez programas
sueltos para sacar capturas sin pantalla, hacer jugar a un bot y medir tiempos
con `time.perf_counter`, todos sustituyendo funciones internas
(`Media.poll_events`, `Media.tick`). Eso indica que faltan dos cosas que
también servirán a quien use PyPex y a los agentes de IA (sección 8 del plan
maestro): **ejecutar sin pantalla un número de fotogramas y guardar una
captura**, y **ver cuánto tarda cada parte del fotograma**.

## 3. El recorrido de referencia

Lo que una persona hace en su primera media hora, de principio a fin. Cada
paso se convertirá en una prueba automática (P04-10).

```bash
pypex doctor                 # 1. ¿Está todo instalado?
pypex new mi_juego           # 2. Crea la carpeta con un juego mínimo que funciona
pypex run mi_juego           # 3. Lo ejecuta: un cuadrado que se mueve con las flechas
                             # 4. Edita main.py y se equivoca (sección 2)
pypex run mi_juego           #    → mensaje claro, apuntando a su archivo y línea
pypex run mi_juego --watch   # 5. Cada vez que guarda, el juego se reinicia solo
pypex run mi_juego --stats   # 6. ¿Por qué va lento? FPS y milisegundos en pantalla
pypex doctor mi_juego        # 7. Antes de enseñarlo: revisa el proyecto entero
```

`python -m pypex …` hace lo mismo que `pypex …`, para cuando el comando no
está en el `PATH` (frecuente en Windows).

## 4. Comandos

### `pypex new <carpeta>`

Crea una carpeta con:

| Archivo | Contenido |
| --- | --- |
| `main.py` | `load`, `update(dt)`, `draw` y `keypressed`; un personaje que se mueve con las flechas y `Escape` para salir. Unas 30 líneas comentadas en español. |
| `assets/player.png` | Una imagen original generada por PyPex. |
| `README.md` | Cómo ejecutarlo, qué hace cada función y enlaces a la guía y a los tutoriales. |

No sobrescribe una carpeta que ya tenga archivos. El resultado se ejecuta igual
con `python main.py` que con `pypex run`.

### `pypex run [carpeta o archivo]`

Ejecuta `main.py` de la carpeta (por defecto, la actual), como `love .`. Antes
de abrir la ventana revisa las funciones del juego (sección 5). Opciones:

| Opción | Para qué |
| --- | --- |
| `--watch` | Reinicia el juego al guardar cualquier `.py`, imagen, sonido o mapa de la carpeta (sección 6). |
| `--stats` | Muestra encima del juego FPS, milisegundos de `update` y de `draw` y el peor fotograma del último segundo (sección 7). |
| `--profile` | Al cerrar, lista las funciones **del juego** que más tiempo han usado (con `cProfile` de Python). |
| `--frames N` | Cierra el juego después de `N` fotogramas. |
| `--headless` | Sin ventana ni sonido; para pruebas, integración continua y agentes. |
| `--screenshot archivo.png` | Guarda el último fotograma dibujado. |
| `--seed N` | Fija el azar (`random.seed`) para que dos ejecuciones sean iguales. |

Ejemplo de uso por un agente o en integración continua:

```bash
pypex run games/defense --headless --frames 120 --seed 1 --screenshot fortin.png
```

### `pypex doctor [carpeta]`

Sin carpeta revisa el **entorno**: versión de Python, de pygame-ce y de PyPex,
si hay vídeo y sonido, y si el entorno virtual está activado. Con carpeta
revisa además el **proyecto**:

- que existe `main.py` y llama a `px.run()`;
- que las funciones tienen los nombres y parámetros que PyPex espera;
- que existen las imágenes, sonidos y mapas que el código pide con texto fijo
  (`"assets/nave.png"`), con sugerencias si un nombre se parece a otro;
- que los mapas de texto tienen filas del mismo ancho;
- que el juego arranca y dibuja 60 fotogramas sin pantalla sin errores.

Cada problema dice **qué pasa, dónde y cómo arreglarlo**. Termina con código de
salida 0 si todo está bien y 1 si no, para usarlo en integración continua.

### `pypex version`

Versión de PyPex, de pygame-ce, de SDL y de Python, para copiarla al pedir
ayuda.

## 5. Mensajes de error (cambios en el motor)

Estos cambios están en `px.run()`, así que también los ve quien ejecute
`python main.py`:

1. **Nombres parecidos.** Si el archivo define una función con un nombre muy
   parecido a una de PyPex (`updte`, `Draw`, `key_pressed`, `mouse_pressed`),
   se avisa en la terminal al empezar. Es un aviso, no un error: el juego
   sigue.
2. **Parámetros.** Antes de abrir la ventana se comprueba que cada función
   recibe lo que PyPex le pasará (`update(dt)`, `keypressed(key)`,
   `mousepressed(x, y, button)`…). Si no, `TypeError` en español con el archivo
   y la línea de la función.
3. **Rutas.** Los errores de recurso no encontrado añaden «¿Quisiste decir…?»
   si hay un archivo de nombre parecido.
4. **Dónde está el error.** Si una función del juego lanza una excepción, la
   traza completa se conserva (no se silencia nada, plan maestro §9) y al
   final se añade una línea que señala el archivo y la línea **del juego**,
   no del motor.

La forma exacta de cada mensaje se fija en el contrato en P04-04.

## 6. Recarga al guardar

Hay dos formas de «recarga en caliente»:

| Forma | Ventaja | Problema |
| --- | --- | --- |
| **Reiniciar** el juego entero al guardar | Siempre correcta: el juego empieza de cero con el código y los recursos nuevos. Fácil de explicar. | Se pierde la partida en curso. |
| Recargar **en caliente** sin reiniciar | Se ve un cambio de imagen sin perder la partida. | Para el código no es fiable en Python (el estado del módulo queda a medias); LÖVE tampoco lo hace. Para imágenes sí es viable; para mapas no, porque el juego los cambia (`set`). |

**Propuesta:** `--watch` **reinicia** el juego (en un proceso nuevo, en la
misma posición de pantalla) al guardar cualquier archivo del proyecto. La
recarga de imágenes sin reiniciar queda como mejora opcional (P04-09b) si el
usuario la quiere; el código nunca se recarga en caliente.

## 7. Rendimiento

`--stats` dibuja una caja pequeña en una esquina, encima del juego y fuera de
la cámara:

```text
60 FPS · update 1.2 ms · draw 3.4 ms · peor 6.1 ms
```

No hace falta API nueva para esto. **No** se añade `px.timer` (como
`love.timer`) salvo que el recorrido lo pida: los tres juegos llevan su propio
reloj sumando `dt` y nunca necesitaron otro.

`--profile` usa `cProfile` de la biblioteca estándar y enseña solo las
funciones de los archivos del juego, ordenadas por tiempo total, para que la
respuesta a «¿qué parte de mi juego es lenta?» sea una lista de sus propias
funciones.

## 8. Lo que cambia en el paquete

- Nuevo módulo `pypex.cli` y `pypex/__main__.py` (para `python -m pypex`).
- `[project.scripts] pypex = "pypex.cli:main"` en `pyproject.toml`: al
  instalar el paquete aparece el comando `pypex`.
- La plantilla y su imagen viajan dentro del paquete.
- Sin dependencias nuevas: `argparse`, `cProfile`, `difflib`, `inspect` y
  `subprocess` son de la biblioteca estándar. `--watch` comprueba las fechas
  de modificación cada medio segundo en lugar de usar una biblioteca externa.
- La API de juego (`px.graphics`, `px.keyboard`…) no cambia; solo los mensajes
  de error de `px.run()` y los recursos.

## 9. Cuestiones abiertas (para el usuario)

| ID | Pregunta | Propuesta |
| --- | --- | --- |
| A-011 | ¿Los comandos van en inglés (`new`, `run`, `doctor`) o en español (`nuevo`, `ejecutar`, `revisar`)? | **Inglés**, con todos los mensajes en español: es la misma regla que la API (`load`, `update`, `draw`) y lo que se encuentra en otras herramientas. |
| A-012 | ¿`--watch` reinicia el juego o recarga en caliente? | **Reiniciar.** Recarga de imágenes sin reiniciar solo si el usuario la quiere (P04-09b). |
| A-013 | ¿Una plantilla o varias (arcade, plataformas, defensa)? | **Una**, mínima. Los tres juegos de referencia y sus tutoriales ya sirven de punto de partida para lo demás. |
| A-014 | Si el juego falla, ¿se muestra el error solo en la terminal o también en la ventana, como la pantalla azul de LÖVE? | **Solo en la terminal** en 0.4, con la línea del juego destacada. Una pantalla de error en la ventana se puede añadir después si quien empieza no mira la terminal. |

## 10. Fuera de alcance en 0.4

Empaquetar juegos como ejecutables (1.0), Studio y editor visual (0.5),
depurador paso a paso (se usa el de Python o el del editor), editor de mapas,
publicar en PyPI (bloqueado por la licencia, P00-07), recarga de código en
caliente, entrada simulada desde la línea de órdenes (`--keys`) salvo que el
recorrido la necesite, y `px.timer`.

## 11. Pruebas previstas

- **Recorrido de referencia:** los siete pasos de la sección 3 en una carpeta
  temporal, con `--headless`: crear, ejecutar, provocar cada error de la
  sección 2 y comprobar el mensaje, `doctor` con código 0 y 1.
- **Comandos:** cada opción de `run`; `new` no sobrescribe; `python -m pypex`
  equivale a `pypex`.
- **Los tres juegos** arrancan con `pypex run … --headless --frames 120`, y
  dos ejecuciones con la misma `--seed` dan la misma captura.
- **`--watch`:** al tocar un archivo el juego se reinicia una sola vez.
- **Manual:** el recorrido con ventana real en Linux y en Windows (el comando
  `pypex` en el `PATH` de Windows es justo lo que más falla entre sistemas).

## 12. Cambios al implementarlo (13 de diciembre de 2026)

- **`--headless` fija además `dt` en 1/60 s y no espera** entre fotogramas: sin
  eso, dos ejecuciones con la misma `--seed` no daban la misma captura y 120
  fotogramas tardaban 2 s en lugar de unas décimas.
- **`pypex doctor` sale con 0 si solo hay avisos** (con 1 si hay errores): un
  equipo sin pantalla o sin el comando en el `PATH` no es un fallo del
  proyecto. Comprueba también recursos pedidos con f-strings
  (`f"maps/{n}.txt"`): al menos un archivo debe encajar.
- **`--watch` no conserva la posición de la ventana**: SDL la vuelve a colocar
  donde suele (normalmente centrada). Los archivos que escribe el propio juego
  también lo reinician, salvo la captura de `--screenshot`.
- **La caja de `--stats` sale en la captura** de `--screenshot`: es lo que se ve.
- **`import pypex` oculta el saludo de pygame-ce** en la terminal; las
  versiones las da `pypex version`.
- **La plantilla tiene unas 50 líneas** en lugar de 30: los comentarios de cada
  función y el movimiento en cuatro direcciones.
- **Nota con la línea del juego:** usa `add_note` de Python 3.11; con 3.10,
  `pypex run` la imprime aparte y `python main.py` no la muestra.
- **Recarga de imágenes sin reiniciar (P04-09b):** no se hace (A-012).
