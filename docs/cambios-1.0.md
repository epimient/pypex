# Pasar un juego de 0.5 a 1.0

Qué revisar en un juego hecho con PyPex 0.5 para que funcione igual con las
versiones siguientes, y qué hay de nuevo. La mayoría de los juegos no
necesitan ningún cambio. El detalle de cada versión está en el
[registro de cambios](../CHANGELOG.md).

> Esta guía recoge los cambios hasta **0.15.0**. Se completará al publicar la
> 1.0; desde 0.5.0, una versión menor solo rompe algo con un aviso claro y
> una entrada aquí ([política de versiones](contrato-api.md#política-de-versiones-desde-050-d-045)).

## Comprueba tu juego en un minuto

```bash
pip install --upgrade pypex-engine
pypex doctor mi_juego
pypex run mi_juego
```

`pypex doctor` arranca el juego 60 fotogramas sin pantalla y avisa de los
errores. Después, revisa los nueve puntos siguientes: solo te afectan si tu
juego hace exactamente lo que describen.

## Lo que puede cambiar en tu juego

### 1. Funciones con nombres que ahora usa PyPex

Desde 0.6, PyPex llama solo a tres funciones nuevas si existen en tu
`main.py` o en una escena: `textinput(text)`, `wheelmoved(x, y)` y `quit()`.
Si tu juego ya tenía una función propia con alguno de esos nombres, ahora se
llamará en momentos que no esperabas.

El caso delicado es `quit`: PyPex la llama al cerrar el juego y, **si
devuelve `True`, el juego no se cierra**.

```python
# Antes (0.5): una función propia que se llamaba a mano
def quit():
    guardar_partida()
    return True
```

Cámbiale el nombre (por ejemplo, `salir`) y cambia también donde la llamas.
O, si lo que quieres es guardar al cerrar, aprovecha la nueva: deja que no
devuelva nada.

```python
# Desde 0.6: PyPex la llama al cerrar la ventana o con px.quit()
def quit():
    guardar_partida()
```

### 2. `px.graphics.clear()` sin argumentos

Antes limpiaba en negro; ahora limpia con el **color de fondo** del juego
(el de `set_background_color`, negro si no lo cambiaste). Si llamabas a
`clear()` para pintar de negro con otro fondo, pide el negro:

```python
px.graphics.clear(0, 0, 0)
```

### 3. `clear` con uno o dos números

`clear(0.5)` antes pintaba de rojo oscuro, porque los canales que faltaban
valían 0. Ahora da `TypeError`: pasa los tres canales (`clear(0.5, 0, 0)`) o
ninguno.

### 4. Cambiar el tamaño o la ruta de una imagen o una fuente

`sprite.width = 64` no daba error pero tampoco cambiaba nada. Ahora da
`AttributeError` con lo que hay que hacer. `width`, `height` y `path` de las
imágenes, `size` y `path` de las fuentes y los campos de los recortes son de
solo lectura. Para dibujar más grande, usa la escala de `draw`:

```python
px.graphics.draw(nave, x, y, scale_x=2)
```

### 5. Crear objetos con su clase

`Sprite(...)`, `Font(...)`, `Quad(...)`, `Source(...)`, `TileMap(...)` y
`Hit(...)` no forman parte de la API: pueden cambiar sin aviso. Créalos
siempre con `px.graphics.new_sprite`, `new_font`, `new_quad`,
`px.audio.new_source`, `px.tilemap.load`, etc.

### 6. Errores más precisos (0.9, D-063)

Una llamada con un argumento del tipo equivocado produce ahora siempre
`TypeError`; antes, en algunas funciones, `ValueError` (por ejemplo,
`px.run("Juego", 1.5, 600)` o `rectangle(3, …)`). `Source.set_looping`
solo acepta `True` o `False`. Solo te afecta si tu juego captura
`ValueError` en esas llamadas.

### 7. `translate` con `nan` o `inf` (0.10)

`px.graphics.translate` con un valor que no es un número finito produce
`ValueError`; antes dibujaba fuera de la pantalla sin avisar. Si te pasa,
busca la división por cero o la cuenta que da `nan` antes de esa llamada.

### 8. Casillas con decimales y nombres de guardado (0.14)

`TileMap.get`, `set`, `inside` y `cell_rect` exigen enteros: `inside(1.5, 0)`
devolvía `True` o `False` y ahora da `TypeError`. Pasa los píxeles por
`map.cell_at(x, y)`, que devuelve la casilla. `px.save` ya no admite los nombres
que Windows reserva (`aux`, `con`, `nul`…) ni los que terminan en punto o
espacio: cámbialos si tu juego los usaba, o sus partidas no se encontrarán.

### 9. Partículas y vibración con valores raros (0.15)

Las partículas y `px.gamepad.vibrate` rechazan ahora lo que antes aceptaban en
silencio o rompía con un error en inglés: `nan` e infinitos dan `ValueError`;
un canal de color o una posición que no son números, `TypeError`.
`system.update(dt)` con `dt` negativo da `ValueError`: si tu juego rebobinaba
las partículas así, usa `clear()` y vuelve a emitir.

## Lo nuevo que puedes aprovechar

Todo esto es opcional; un juego de 0.5 funciona sin usarlo.

| Novedad | Para qué | Dónde |
| --- | --- | --- |
| `px.window` | Pantalla completa sin deformar el juego, título y tamaño con el juego en marcha. | [Referencia](referencia-api.md#pxwindow) |
| `px.timer` | Segundos desde que empezó el juego, último `dt` y FPS. | [Referencia](referencia-api.md#pxtimer) |
| `draw(..., angle=, scale_x=, scale_y=, origin_x=, origin_y=)` | Girar y escalar imágenes y recortes. | [Referencia](referencia-api.md#imágenes) |
| `textinput(text)` | Escribir un nombre, con mayúsculas, tildes y `ñ`. | [Funciones que escribes tú](referencia-api.md#funciones-que-escribes-tú) |
| `wheelmoved(x, y)` | La rueda del ratón. | [Funciones que escribes tú](referencia-api.md#funciones-que-escribes-tú) |
| `quit()` | Guardar al cerrar o preguntar «¿Seguro?». | [Funciones que escribes tú](referencia-api.md#funciones-que-escribes-tú) |
| `pypex export` | Repartir el juego sin que haga falta Python. | [Publica tu juego](publica-tu-juego.md) |
| `px.save` (0.7) | Guardar el récord, las opciones o la partida. | [Referencia](referencia-api.md#pxsave) |
| `px.gamepad` (0.7) | Jugar con mando. | [Referencia](referencia-api.md#pxgamepad) |
| `set_blend_mode`, `set_scissor`, `set_line_width` (0.7) | Luces que brillan, paneles con recorte, líneas gruesas. | [Referencia](referencia-api.md#grosor-recorte-y-mezcla) |
| `px.window.set_icon` (0.7) | El icono de tu juego en la barra de tareas. | [Referencia](referencia-api.md#pxwindow) |
| `px.window.set_scale` (0.8) | Una ventana al doble, nítida, sin tocar las coordenadas del juego. | [Referencia](referencia-api.md#una-ventana-más-grande-y-nítida) |
| `px.mouse.set_visible` (0.8) | Ocultar el puntero para dibujar uno propio o jugar con mando. | [Referencia](referencia-api.md#pxmouse) |
| `pypex-engine[physics]` (0.8) | Física: cosas que caen, ruedan y se apilan, también al exportar. Desde 0.11, con `px.physics`. | [Física](fisica.md) |
| `polygon`, `ellipse`, `arc`, `points` (0.10) | Más formas sin imágenes. | [Referencia](referencia-api.md#formas) |
| `rotate`, `scale` (0.10) | Cámara con zoom y giro. | [Referencia](referencia-api.md#cámara) |
| `new_canvas`, `set_canvas`, `get_pixel` (0.10) | Dibujar en una imagen: luces, terreno que se rompe, mapas dibujados una vez. | [Referencia](referencia-api.md#canvas-dibujar-en-una-imagen) |
| `new_source(path, "stream")`, `set_pan`, `set_pitch` (0.10) | Música larga, sonidos a un lado y con otro tono. | [Referencia](referencia-api.md#pxaudio) |
| `px.math.noise` (0.10) | Ruido para cuevas, nubes o temblores suaves. | [Referencia](referencia-api.md#pxmath) |
| `set_grabbed`, `set_relative_mode`, `mousemoved` (0.10) | Ratón atrapado en la ventana o relativo, para apuntar. | [Referencia](referencia-api.md#pxmouse) |
| `px.system.get_clipboard_text`, `set_clipboard_text` (0.10) | Copiar y pegar texto, como un código de partida. | [Referencia](referencia-api.md#pxsystem) |
| `draw(..., color=)` (0.11) | Teñir una imagen o hacerla transparente. | [Referencia](referencia-api.md#imágenes) |
| `draw(..., centered=True)` (0.12) | Colocar y girar una imagen por su centro. | [Referencia](referencia-api.md#imágenes) |
| `new_spring_joint`, `set_motor` (0.12) | Muelles y motores: vehículos, puertas, plataformas. | [Física](fisica.md#muelles-y-motores) |
| `group=` en las formas (0.13) | Que unas cosas no choquen entre sí: motos de una carrera, balas y quien las dispara. | [Física](fisica.md#material) |
| `set_pitch` en un bucle (0.13) | Un motor, una sirena o el viento que cambian de tono mientras suenan. | [Referencia](referencia-api.md#pxaudio) |
| `px.input` (0.13) | Reunir teclas, ratón y mando en acciones que el jugador puede cambiar. | [Referencia](referencia-api.md#pxinput) |
| `px.keyboard.set_key_repeat`, `px.mouse.set_position`, cursor con imagen y partículas con `end_size`, `end_color`, `spin`, `damping` y `rate` (0.15) | Recorrer menús dejando la tecla pulsada, cursores propios, humo y fuego que salen solos. | [Referencia](referencia-api.md#partículas) |
| `pypex mcp` y `pypex run --press` (0.14) | Que un agente de IA consulte la API, revise el juego y lo juegue sin ventana. | [PyPex y la IA](ia.md) |
| `raycast(..., ignore_group=)` y `px.mouse.set_cursor` (0.13) | Omitir un grupo al lanzar un rayo y elegir un cursor del sistema. | [Referencia](referencia-api.md#pxphysics) |
| `px.gamepad.vibrate` (0.10) | Que el mando vibre con los golpes. | [Referencia](referencia-api.md#pxgamepad) |
