# Inicio rápido

De cero a un juego que se mueve en unos minutos, y qué hacer cuando algo falla.
Es el recorrido de referencia de PyPex
([diseño](diseno-herramientas.md), sección 3). Después, sigue con el
[tutorial de Invasores](tutorial/README.md).

## 1. Instalar

Crea un entorno para tus juegos e instala PyPex desde PyPI, una sola vez:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install pypex-engine
```

Si trabajas con una copia del repositorio, instálalo desde su carpeta raíz con
`python -m pip install -e ".[dev]"`.

En cada terminal nueva, vuelve a activar el entorno (la segunda línea).
Comprueba que todo está en su sitio:

```bash
pypex doctor
```

Cada línea empieza por `[ok]`, `[aviso]` o `[error]`, y cada aviso o error dice
cómo arreglarlo. Si la terminal no encuentra el comando `pypex`, el entorno no
está activado; mientras tanto, `python -m pypex doctor` hace lo mismo.

## 2. Crear un juego

```bash
pypex new mi_juego
```

Se crea la carpeta `mi_juego` con:

- `main.py`: el juego, unas 50 líneas comentadas.
- `assets/player.png`: la imagen del personaje.
- `README.md`: qué hace cada función y cómo ejecutarlo.

`pypex new` nunca toca una carpeta que ya tenga archivos.

## 3. Ejecutarlo

```bash
pypex run mi_juego
```

Se abre una ventana con un personaje que se mueve con las flechas o con WASD.
Escape cierra el juego. Dentro de la carpeta basta con `pypex run`, y
`python main.py` también funciona.

Abre `mi_juego/main.py`. Tiene cuatro funciones que PyPex llama por ti:

| Función | Cuándo |
| --- | --- |
| `load()` | Una vez, al empezar: carga aquí imágenes y sonidos. |
| `update(dt)` | Unas 60 veces por segundo; `dt` son los segundos desde la anterior. |
| `draw()` | Después de cada `update`, con la pantalla ya limpia. |
| `keypressed(key)` | Cada vez que se pulsa una tecla. |

Al final, `px.run("Mi juego", WIDTH, HEIGHT)` abre la ventana y empieza a
llamarlas.

## 4. Cambiar algo (y equivocarse)

Prueba a cambiar `SPEED = 200` por `SPEED = 400` y vuelve a ejecutar. Si te
equivocas, PyPex te dice dónde y cómo arreglarlo:

| Si escribes… | PyPex dice… |
| --- | --- |
| `def updte(dt):` | `PyPex: aviso: mi_juego/main.py, línea 22: la función updte se parece a update, pero PyPex solo llama a update. ¿Querías escribir def update(dt):?` |
| `def update():` | `TypeError: update debe recibir dt (escribe def update(dt):); tu juego la define como update() en mi_juego/main.py, línea 22.` |
| `"assets/playr.png"` | `FileNotFoundError: No se encontró la imagen 'assets/playr.png' … ¿Quisiste decir 'assets/player.png'?` y, al final, `En tu juego: mi_juego/main.py, línea 17, en load()`. |
| Borras `px.run(...)` | `PyPex: mi_juego/main.py terminó sin llamar a px.run(), así que no se abrió ninguna ventana. Añade al final del archivo: px.run("Mi juego", 640, 480)` |

Cuando un error viene de Python, la traza termina en la línea de tu archivo
donde está el problema: léela de abajo arriba.

## 5. Ver cada cambio al guardar

```bash
pypex run mi_juego --watch
```

Cada vez que guardas `main.py`, una imagen, un sonido o un mapa, el juego se
cierra y vuelve a abrirse con el cambio. Si el cambio tiene un error, lo verás
en la terminal y PyPex esperará a que lo arregles y guardes otra vez. Pulsa
Ctrl+C en la terminal para terminar.

El juego **se reinicia desde el principio**: la partida en curso se pierde.

## 6. ¿Por qué va lento?

```bash
pypex run mi_juego --stats
```

Arriba a la izquierda aparece una línea como
`60 FPS · update 1.2 ms · draw 3.4 ms · peor 6.1 ms`. A 60 FPS cada fotograma
dispone de 16,7 ms; si `update` más `draw` se acercan a esa cifra, el juego irá
a saltos. Para saber qué función tuya tiene la culpa:

```bash
pypex run mi_juego --profile
```

Al cerrar el juego verás tus funciones ordenadas por el tiempo que usaron.

## 7. Antes de enseñarlo

```bash
pypex doctor mi_juego
```

Revisa el proyecto entero: que `main.py` llama a `px.run()`, que las funciones
se llaman como PyPex espera y reciben lo que deben, que existen todas las
imágenes, sonidos y mapas que pides y que el juego arranca sin errores.

## Para pruebas, capturas y agentes

`--headless` ejecuta el juego sin ventana ni sonido y con un `dt` fijo, así que
dos ejecuciones con la misma `--seed` dan exactamente la misma imagen:

```bash
pypex run mi_juego --headless --frames 120 --seed 1 --screenshot captura.png
```

Si trabajas con un agente de IA, mira [PyPex y la IA](ia.md): herramientas,
skills y documentación para él.

Todas las órdenes y opciones están en la
[referencia](referencia-api.md#el-comando-pypex) y, con todo detalle, en el
[contrato](contrato-api.md).

## Siguientes pasos

- [Tutorial de Invasores](tutorial/README.md): un juego completo en 10 pasos.
- [Tutorial de Brinco](tutorial/brinco.md): plataformas, mapas, cámara y animaciones.
- [Tutorial de Fortín](tutorial/fortin.md): ratón, caminos, partículas e interfaz.
