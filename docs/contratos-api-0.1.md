# Contrato de la API 0.1

**Estado:** validado por el prototipo 0.0 en Linux; Windows pendiente. Este archivo define el comportamiento esperado de la API pública. Una firma puede cambiar en 0.1 si un juego demuestra un problema; el cambio debe registrarse en `decisiones/README.md` y reflejarse en ejemplos y pruebas.

## Reglas comunes

- Las posiciones y tamaños se expresan en píxeles lógicos, con origen `(0, 0)` arriba a la izquierda y eje `y` positivo hacia abajo.
- `dt` es un número de segundos transcurridos desde la actualización anterior. El motor lo calcula y lo entrega a cada `update(dt)`. El bucle apunta a 60 FPS y limita `dt` a `0.1` s (`clamp_dt`) para amortiguar pausas largas (D-013).
- En 0.1 existe **una escena activa**. No hay pila, escenas superpuestas ni árbol de nodos obligatorio.
- Los métodos públicos de ciclo de vida del usuario se ejecutan en el hilo del bucle principal. Ningún sistema de 0.1 promete seguridad para uso concurrente.
- Una excepción del código del juego se propaga con su traceback; el motor intenta detener y desvincular la escena activa y libera Pygame. Si `stop()` también falla, el error original sigue siendo el principal y el de cierre queda como causa.
- Los nombres de acciones de entrada son cadenas definidas por el juego. Las teclas se asignan aparte y no se codifican dentro de la lógica del jugador.

## `Game`

| Miembro | Contrato |
| --- | --- |
| `Game(title, width, height, *, root=None)` | Construye la configuración sin abrir ventana. `width` y `height` son enteros positivos. `root` fija la raíz de recursos; por defecto es el directorio del script de entrada, con respaldo al directorio actual (D-016). |
| `game.load_scene(scene)` | Establece la escena inicial antes de `run`. No llama a `start` hasta que el entorno multimedia esté listo. Solo puede haber una inicial. |
| `game.change_scene(scene)` | Solicita sustituir la escena activa. Durante un fotograma, el cambio se aplica después de `update` y antes de `draw`; no se actualiza la escena nueva en ese mismo fotograma. |
| `game.input` | Servicio de entrada por acciones. Se configura antes de `run` y puede consultarse durante las funciones de ciclo de vida. |
| `game.graphics` | Servicio de dibujo y carga de recursos del fotograma actual (D-011, D-017). Disponible solo durante `run`, desde los métodos de ciclo de vida; fuera de `run` produce `RuntimeError`. |
| `game.root` | Raíz de recursos ya resuelta, en formato `pathlib.Path` (D-016). |
| `game.surface` | Superficie de la ventana, disponible solo durante `run` (D-018). Fuera de `run` produce `RuntimeError`. |
| `game.pygame` | Módulo `pygame` real, siempre disponible, para casos avanzados (D-018). |
| `game.run()` | Inicializa, ejecuta el bucle hasta recibir cierre y libera recursos. Es bloqueante; una instancia no se ejecuta dos veces ni en paralelo. |
| `game.quit()` | Solicita cierre ordenado al terminar el fotograma actual. |

`Game.run()` requiere una escena inicial. Cerrar la ventana equivale a solicitar `quit`. Si `change_scene` se pide varias veces durante el mismo fotograma, **gana la última solicitud**. Pedir la escena activa cancela una transición pendiente; no reinicia esa escena. La escena anterior recibe `stop()` una vez antes de que la nueva reciba `start()`. Si falla una función de ciclo de vida durante `run`, el motor intenta `stop()` en la escena activa, desvincula escena y entidades y cierra Pygame. Un fallo adicional en `stop()` no sustituye al error original: queda como su causa. Si `stop()` es el único método de ciclo de vida que falla, se propaga ese error tras desvincular la escena. No se admite reanudar la misma instancia de `Game` después de un fallo (D-019).

## `Scene`

| Miembro | Contrato |
| --- | --- |
| `scene.start()` | Método del juego, una vez al entrar en la escena. Puede añadir entidades. |
| `scene.update(dt)` | Método de la escena, antes de actualizar sus entidades. |
| `scene.draw()` | Método de dibujo de fondo o elementos propios, antes de dibujar sus entidades. |
| `scene.stop()` | Método del juego al salir; luego se desvinculan sus entidades. |
| `scene.add(entity)` | Añade una entidad a la escena. Si se llama durante `update`, la entidad empieza al final de esa actualización y se dibuja en el fotograma actual; se actualiza desde el siguiente. |
| `scene.remove(entity)` | Solicita retirar una entidad. Si ocurre durante `update`, ya no se dibuja en el fotograma actual y se desvincula al terminar la actualización. |
| `scene.game` | Referencia de solo lectura al `Game` que posee la escena mientras está activa. |
| `scene.entities` | Tupla de solo lectura con las entidades incorporadas, en orden de incorporación. |

Las entidades se actualizan y dibujan en orden de incorporación. Una misma entidad no puede añadirse dos veces ni pertenecer simultáneamente a dos escenas; el motor emite un error claro. Añadir entidades antes de entrar en la escena es válido; reciben `start()` al activarse. Las entidades presentes al terminar `Scene.update` se actualizan en ese fotograma; las añadidas durante `update` se actualizan desde el siguiente. Una entidad retirada durante `Scene.update` ya no se actualiza ni se dibuja en ese fotograma. `add` y `remove` solicitados fuera de `update` se aplican en el siguiente punto de aplicación del fotograma; ninguna función de ciclo de vida ve una colección mutando mientras itera. Si una escena se reutiliza tras salir, se reenganchan sus entidades y reciben `start()` de nuevo después de `Scene.start` (D-015). Al desactivar una escena se cancelan las altas aún pendientes y se limpian las colas de cambios; esto también ocurre si `start()` falla (D-019).

## `Entity`

| Miembro | Contrato |
| --- | --- |
| `Entity(x=0, y=0)` | Crea una entidad con posición inicial en píxeles lógicos. |
| `entity.position` | `Vec2` mutable con componentes `x` e `y` en píxeles lógicos (D-012). |
| `entity.start()` | Método llamado una vez por incorporación efectiva a una escena activa. |
| `entity.update(dt)` | Método de lógica después de `Scene.update(dt)`. |
| `entity.draw()` | Método de dibujo después de `Scene.draw()`. |
| `entity.scene`, `entity.game` | Referencias de solo lectura mientras la entidad esté incorporada a una escena activa. |

La entidad no controla por sí misma el bucle ni crea la ventana. Puede solicitar cambios mediante su escena o juego. Para 0.1 no se promete una jerarquía padre-hijo. Una entidad retirada queda libre para incorporarse a otra escena (D-015); su método `start()` se ejecuta de nuevo al incorporarse.

## Colisión rectangular

`pypex.Rect` representa un rectángulo alineado a los ejes (AABB) en píxeles lógicos. No expone `pygame.Rect` ni tipos de Pygame en la API pública (D-021).

| Miembro | Contrato |
| --- | --- |
| `Rect(x, y, width, height)` | Crea un rectángulo con posición y tamaño. Las coordenadas pueden ser negativas; `width` y `height` deben ser números no negativos y producen `ValueError` si son negativos. |
| `rect.left`, `rect.top`, `rect.right`, `rect.bottom` | Bordes calculados a partir de `x`, `y`, `width` y `height`; son de solo lectura. |
| `rect.overlaps(other)` | Devuelve `True` solo si ambos rectángulos comparten un área positiva. Dos rectángulos que solo comparten borde, o con ancho o alto cero, no colisionan. Exige otro `Rect` y produce `TypeError` con otro tipo. |
| `rect.copy()` | Devuelve una copia independiente. |
| `rect.as_tuple()` | Devuelve `(x, y, width, height)` como tupla de `float`. |

La colisión usa las coordenadas flotantes del juego; el redondeo se aplica solo al dibujar. Un juego calcula su zona de impacto a partir de `entity.position`, el tamaño del sprite y el margen que decida. 0.1 no incluye colisión de círculos, máscaras de píxeles ni resolución física de penetraciones.

## `Input`

`game.input` es el servicio principal. Expone:

| Miembro | Contrato |
| --- | --- |
| `input.bind(action, key)` | Asocia una tecla con una acción. Se podrán asociar varias teclas a la misma acción. `key` es un nombre (`'left'`, `'a'`, `'space'`, `'f1'`) o un código entero de tecla; no exige constantes de Pygame ni `pygame.init()` (D-014). |
| `input.is_pressed(action)` | Devuelve `True` mientras cualquier tecla asignada a la acción está sostenida. |
| `input.just_pressed(action)` | Devuelve `True` solo en el fotograma en que la acción pasa de inactiva a activa. |
| `input.just_released(action)` | Devuelve `True` solo en el fotograma en que pasa de activa a inactiva. |

Una acción desconocida produce un error explícito, para detectar errores de escritura. El estado de entrada se actualiza una vez por fotograma, antes de las funciones de ciclo de vida `update`. El juego de referencia vinculará como mínimo movimiento izquierda, movimiento derecha y disparo. Ratón, mando, remapeo en ejecución y combinaciones de teclas quedan para una fase posterior si el juego no los necesita.

El borrador `pypex.md` mostraba `Input.is_pressed(...)` como acceso global. El contrato usa `game.input` para evitar estado global entre instancias; el juego accede mediante `entity.game.input`. La ergonomía se validó con el ejemplo de 0.0.

## `Graphics`, sprites y recursos

`game.graphics` es el único punto de dibujo de 0.1 (D-011). Las coordenadas y tamaños son los mismos píxeles lógicos de la sección común; el motor redondea al píxel más cercano al dibujar. Los colores usan el rango `0.0–1.0`, igual que en LÖVE.

| Miembro implementado | Contrato |
| --- | --- |
| `graphics.set_color(r, g, b, alpha=1.0)` | Fija el color de las formas siguientes. Cada canal debe estar entre `0.0` y `1.0`; un valor fuera de rango produce `ValueError`. |
| `graphics.rectangle(mode, x, y, width, height)` | Dibuja un rectángulo con `mode` `"fill"` o `"line"`. Un modo desconocido produce `ValueError`. |
| `graphics.clear(color=None)` | Limpia el lienzo; sin argumento usa negro. |
| `graphics.size` | `(ancho, alto)` del lienzo en píxeles lógicos. |
| `graphics.root` | Raíz resuelta desde la que se cargan los recursos (D-016). |
| `graphics.new_sprite(path)` | Carga una imagen y devuelve un `Sprite` con `.path`, `.width` y `.height`; equivale a `love.graphics.newImage`. Una ruta absoluta se usa tal cual; una relativa se resuelve contra `graphics.root` (D-017). |
| `graphics.draw(sprite, x, y)` | Dibuja el sprite con su esquina superior izquierda en `(x, y)`, respetando su transparencia. Exige un `Sprite` creado por `new_sprite`; otro objeto produce `TypeError`. |
| `graphics.new_font(path=None, size=16)` | Carga una fuente TrueType desde `root`; `path=None` usa la fuente incluida por Pygame. `size` debe ser un entero positivo. Equivale a `love.graphics.newFont`. |
| `graphics.set_font(font)` | Fija la fuente que usará `print`. Exige un `Font` creado por `new_font`. |
| `graphics.print(text, x, y)` | Dibuja texto con la fuente y el color activos. Sin `set_font` usa la fuente por defecto de 16 px. |
| `font.measure(text)` | Devuelve `(ancho, alto)` que ocuparía el texto, en píxeles. |
| `font.size`, `font.path` | Tamaño en puntos y ruta resuelta, o `None` para la fuente por defecto. |

Cargar un recurso fuera de `Game.run` produce `RuntimeError` con la indicación de hacerlo en `Scene.start` o `Entity.start`. Un archivo ausente produce `FileNotFoundError` mostrando la ruta pedida y la raíz resuelta. Los juegos cargan sus recursos en `start`, no en `draw`, y no hay caché implícita: cada `new_sprite` o `new_font` hace una carga nueva, como en LÖVE.

El juego nunca presenta el fotograma ni modifica la ventana: eso pertenece a `Game.run`.

Para el Space Invaders sencillo, 0.1 necesita dibujar sprites, texto de puntuación y colisiones rectangulares. La colisión se expone como `Rect.overlaps` (D-021); no se añaden máscaras ni física en 0.1.

## Acceso avanzado a Pygame

`game.surface` y `game.pygame` son la vía de escape explícita para lo que la API de PyPex todavía no cubre (D-018). `game.surface` existe solo durante `run`; `game.pygame` es el módulo real. Un dibujo avanzado se hace desde `Scene.draw` o `Entity.draw`:

```python
self.game.pygame.draw.circle(self.game.surface, (255, 0, 0), (100, 100), 8)
```

El acceso avanzado no autoriza a consumir la cola de eventos, presentar el fotograma, sustituir la ventana ni cerrar Pygame mientras `Game.run()` está activo. El motor conserva la propiedad del bucle, la ventana y la presentación. Toda exposición pública de un tipo de Pygame debe declararse en esta sección y en la política de compatibilidad. Una función que exija `pygame.display.quit()` o `pygame.event.get()` queda fuera de 0.1.

## Comportamientos mínimos para probar

1. `start` ocurre una vez antes del primer `update` y `draw` de cada activación de escena.
2. El orden de `Scene.update`, `Entity.update`, `Scene.draw` y `Entity.draw` coincide con este contrato.
3. Añadir y quitar entidades durante `update` produce el resultado definido arriba sin saltos ni dobles llamadas.
4. Cambiar de escena durante `update` llama a `stop` y `start` en orden y dibuja la nueva escena sin actualizarla antes.
5. Una excepción en una función de ciclo de vida desvincula escena y entidades, libera Pygame y conserva el error original; un error secundario en `stop()` queda como causa.
6. `just_pressed` y `just_released` duran un fotograma; `is_pressed` refleja el estado sostenido.
7. Falta de escena, acción o recurso produce mensajes útiles.

Estado a 12 de diciembre de 2026: los puntos 1–6 están cubiertos por `tests/` y se ejecutan sin ventana real con `SDL_VIDEODRIVER=dummy`. Las pruebas incluyen cancelación de transición, errores en `start`, `update` y `stop`, y limpieza de altas pendientes. El punto 7 está cubierto para escena, acción y recursos: un sprite o una fuente ausentes muestran la ruta pedida y la raíz resuelta. La ejecución sin pantalla está documentada en `docs/compatibilidad.md`; la comprobación visual y de entrada física en Linux y toda la verificación de Windows siguen pendientes.
