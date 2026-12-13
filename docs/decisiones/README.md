# Registro de decisiones de PyPex

Este registro identifica acuerdos vigentes y decisiones que deben resolverse con el prototipo. Una decisión aceptada tiene prioridad sobre el borrador original `pypex.md`. Si se cambia, conserva el motivo y la fecha en un nuevo registro; no reescribas la historia para ocultar por qué se tomó.

## Decisiones aceptadas

| ID | Decisión | Motivo | Estado |
| --- | --- | --- | --- |
| D-001 | Motor 2D sobre Pygame, Python como lenguaje de motor y juegos. | Python como base y menor trabajo multimedia repetido. | Aceptada |
| D-002 | API principal con clases y métodos de ciclo de vida. | POO enseñable y ciclo claro inspirado en LÖVE. | Sustituida por D-022 |
| D-003 | Motor desarrollado primero desde código y Studio independiente en fase posterior. | Un juego completo debe funcionar sin editor. | Aceptada |
| D-004 | Linux y Windows como plataformas iniciales. | Alcance verificable para 0.1. | Aceptada |
| D-005 | Acceso explícito a Pygame para casos avanzados, con bucle y ventana bajo control de PyPex. | Capacidad avanzada sin perder un ciclo de ejecución único. | Vigente; interfaz cambiada por D-022 (`px.graphics.get_surface()`) |
| D-006 | Una escena activa y transición explícita en 0.1, sin pila. | Sencillez de estados al estilo LÖVE. | Sustituida por D-022: el motor no tiene escenas; el juego usa una variable de estado |
| D-007 | Juego de referencia 0.1 inspirado en Space Invaders. | Valida una experiencia completa y exige solo colisión sencilla. | Aceptada |
| D-008 | Licencia objetivo del motor GPL-3.0-only y libertad de licencia para juegos creados con él. | Código abierto del motor y autonomía de autores de juegos. | Aceptada como intención; `LICENSE` y `LICENSE.exception` redactados, revisión legal pendiente (P00-07) |
| D-009 | Entrada principal por acciones configurables. | Separar controles físicos de la intención del juego. | Sustituida por D-022: teclas directas |
| D-010 | `pygame-ce` es la dependencia: `pygame-ce>=2.5.8,<2.6`, con `requires-python>=3.10`. | Distribución activa, paquetes binarios cp310–cp315, licencia LGPL-2.1 compatible con GPL-3.0-only y sin compilación en Linux. | Aceptada; Windows pendiente (P00-01) |
| D-011 | `game.graphics` es un servicio por instancia inspirado en `love.graphics`. `scene.draw()` y `entity.draw()` no reciben argumentos y el juego nunca presenta el fotograma. | LÖVE separa dibujo y lienzo; el servicio evita estado global y conserva las firmas del contrato. | Sustituida por D-022: `px.graphics` es un módulo, como `love.graphics` |
| D-012 | `entity.position` es un `pypex.Vec2` mutable en píxeles lógicos, con aritmética básica. | No expone tipos de Pygame en la API pública y basta para el juego de 0.1. | Sustituida por D-022: sin entidades ni `Vec2` |
| D-013 | Bucle a 60 FPS objetivo y `dt` limitado a 0.1 s mediante `clamp_dt`. | Amortigua pausas largas y evita saltos de simulación; probado con `tests/test_lifecycle.py`. | Aceptada; revisar si el juego de 0.1 lo requiere |
| D-014 | Una tecla se declara por nombre (`'left'`, `'a'`, `'space'`) o por código entero, sin exigir `pygame.init()`. | Mantiene legibles las acciones del juego y no obliga a usar constantes de Pygame. | Vigente para nombres; D-022 retira los códigos enteros de la API pública |
| D-015 | Reactivar una escena reengancha sus entidades y vuelve a llamar a `start()`; una entidad retirada queda libre para otra escena. | Da un comportamiento determinista sin pila de escenas y se puede probar sin ventana. | Sustituida por D-022: sin escenas ni entidades |
| D-016 | La raíz de recursos es el directorio del script de entrada, con respaldo al directorio actual; `Game(..., root=...)` la fija de forma explícita. | Reproduce la carpeta del juego de LÖVE sin estado global; `root=` permite pruebas y lanzadores que no exponen el script. | Vigente; D-022 toma la carpeta del archivo que define las funciones |
| D-017 | Los recursos se cargan desde `graphics`, como en LÖVE: `new_sprite(path)` → `Sprite`, `new_font(path=None, size=16)` → `Font`, `set_font`, `print` y `font.measure`. `Sprite(path)` deja de ser público. | Mantiene un único dueño de rutas y colores, y el vocabulario de LÖVE que guía el diseño. | Vigente con `px.graphics.new_sprite`, `new_font`, `set_font` y `print` |
| D-018 | Acceso avanzado a Pygame: `game.surface` (superficie de la ventana, solo durante `run`) y `game.pygame` (módulo real). Prohibido consumir eventos, presentar, sustituir la ventana o cerrar Pygame. | Vía de escape explícita para lo que la API aún no cubre, sin ceder el bucle ni la ventana. | Sustituida por D-022: `px.graphics.get_surface()` e `import pygame` |
| D-019 | La última solicitud de escena prevalece, incluso cuando pide conservar la escena activa. Ante un fallo de un método de ciclo de vida, `Game` intenta `stop()`, desvincula la escena y sus entidades y cierra Pygame. Si `stop()` también falla, su error queda como causa del original; se cancelan las altas pendientes. | Hace deterministas las transiciones y el cierre tras errores, sin dejar enlaces activos ni ocultar el error principal. | Sustituida por D-022: sin escenas; un error cierra Pygame y se propaga |
| D-020 | El juego de referencia 0.1 es **Invasores de PyPex**: 640×480, 3 vidas, formación de 4×8 enemigos, una bala propia activa, sin audio, sin barreras ni persistencia, con recursos generados. | Valida el núcleo sin añadir audio, física ni persistencia; mantiene la partida corta y verificable. | Aceptada para 0.1; audio y barreras quedan para 0.2 |
| D-021 | `pypex.Rect(x, y, width, height)` con `overlaps(other)` es la API de colisión rectangular: AABB con coordenadas flotantes, bordes que se tocan no colisionan y no se expone `pygame.Rect`. | Cubre proyectiles, enemigos y nave sin filtrar tipos de Pygame; se prueba sin ventana. | Aceptada; `tests/test_rect.py` |
| D-022 | API al estilo de LÖVE (12 de diciembre de 2026): el juego define funciones sueltas `load()`, `update(dt)`, `draw()`, `keypressed(key)` y `keyreleased(key)` y llama a `px.run(title, width, height)`. `px.graphics` y `px.keyboard` son módulos con estado propio (una ventana por proceso). `px.keyboard.is_down(*keys)` consulta teclas por nombre, sin acciones. Se eliminan `Game`, `Scene`, `Entity`, `Input`, `Vec2` y la clase `Graphics`; se conservan `Rect`, `Sprite` y `Font`. | Con clases, mover una nave exigía entender `Game`, `Scene`, `Entity`, herencia, cambios de escena y `self.game.graphics`; Invasores necesitaba `Session`, `GameScene` y tres escenas solo para cumplir la estructura del motor. La filosofía de LÖVE pone el juego primero y deja la organización al autor. Confirmado por el usuario: módulos globales, sin clases de escena y teclas directas. | Aceptada; `tests/test_run.py`, `tests/test_keyboard.py`, `tests/test_graphics.py`, `tests/test_invaders.py` |
| D-023 | Audio al estilo de `love.audio` (12 de diciembre de 2026, inicio de 0.2): `px.audio.new_source(path)` devuelve un `Source` con `play`, `stop`, `pause`, `is_playing`, `set_looping`, `set_volume` y `get_duration`; `px.audio.set_volume`, `get_volume`, `stop` e `is_available` actúan sobre todos. `play()` reinicia el sonido si ya sonaba. Sin salida de audio, **modo silencioso**: todo funciona y nada suena. Los sonidos se cargan en `load()` desde la carpeta del juego. | Mismo vocabulario y forma que `px.graphics` (módulo, carga en `load()`, rutas relativas). El modo silencioso evita que un equipo sin tarjeta de sonido rompa el juego. Sustituye al prototipo de `stash@{1}`, escrito para la API de clases. | Aceptada; `tests/test_audio.py` (7 pruebas) y `tests/test_invaders.py::test_shooting_plays_the_shoot_sound` |
| D-024 | El segundo juego de referencia de 0.2 es **Brinco**, un juego de plataformas: 3 niveles en archivos de texto (mosaicos de 32 px, 15 de alto, 60–100 de ancho), 3 vidas, monedas, enemigos que patrullan y se pisan, bandera de meta, cámara horizontal, animaciones por hojas de imágenes y 5 efectos de sonido. Diseño en `docs/diseno-plataformas.md`. | Necesita justo las piezas de 0.2 (mosaicos, cámara, animaciones, colisiones contra el escenario, audio) sin física general. Aprobado por el usuario el 12 de diciembre de 2026. | Aceptada; cifras ajustables al implementar con registro en bitácora |
| D-025 | Mapas de mosaicos (P02-03): `px.tilemap.load(path, tile_size=32)` y `px.tilemap.from_text(text, tile_size=32)` devuelven un `TileMap`: rejilla de caracteres con `width`, `height`, `get(col, row, default=".")`, `set`, `find`, `inside`, `cell_at(x, y)`, `cell_rect`, `cells_in(rect)` y `draw(images, x=0, y=0)`, que solo dibuja lo visible. El significado de cada carácter (sólido, moneda…) lo decide el juego. | LÖVE no trae mapas; se sigue su estilo (cargar en `load()` un objeto con métodos sencillos) sin imponer un formato externo. Texto plano: editable, legible en pruebas y suficiente para Brinco. `cells_in` prepara las colisiones de P02-06. | Aceptada; `tests/test_tilemap.py` |
| D-026 | Cámara como en LÖVE (P02-04): `px.graphics.translate(dx, dy)` desplaza lo que se dibuja después (formas, sprites, texto y mapas; no `clear`), `push()`/`pop()` guardan y recuperan el desplazamiento y `origin()` lo anula. Cada fotograma empieza sin desplazamiento. `pop()` sin `push()` → `RuntimeError`. No hay objeto cámara: seguir al jugador y no salirse del nivel es lógica del juego. Solo se apila el desplazamiento (no color ni fuente). | Es la forma de LÖVE y basta para Brinco (cámara horizontal). Un objeto cámara añadiría conceptos sin necesidad. `tilemap.draw` usa el desplazamiento para dibujar solo lo visible. | Aceptada; `tests/test_camera.py` |
| D-027 | Animaciones como en LÖVE (P02-05): `px.graphics.new_quad(x, y, width, height)` crea un recorte (`Quad`) y `px.graphics.draw(sprite, x, y, *, quad=None, flip_x=False)` dibuja solo ese recorte y, con `flip_x`, volteado en horizontal **en el mismo sitio** (la esquina superior izquierda no cambia, a diferencia de la escala negativa de LÖVE). Los recortes y volteos se preparan una vez por imagen y se reutilizan. El tiempo de cada animación lo lleva el juego; no hay objeto «animación». | Mismo vocabulario que LÖVE (`newQuad`) con un volteo más fácil para principiantes. Una animación es una lista de recortes y una cuenta con el tiempo: no necesita una clase. | Aceptada; `tests/test_animation.py` |
| D-028 | Choques con el escenario (P02-06): `TileMap.move(rect, dx, dy, solid="#")` mueve un `px.Rect` (lo cambia) primero en `x` y luego en `y`, en pasos de medio mosaico como mucho, y lo deja pegado a la primera casilla cuyo carácter esté en `solid`. Devuelve un `Hit` con `left`, `right`, `top` y `bottom` (verdadero en un `if` si chocó). Fuera del mapa no hay nada sólido. Gravedad, salto y velocidad son del juego. | Cubre lo que pide la sección 9 del diseño sin un motor de física: con pasos de medio mosaico nada atraviesa una casilla aunque `dt` sea el máximo. Mover un eje cada vez permite deslizarse por el suelo y las paredes. | Aceptada; `tests/test_tile_collision.py` |
| D-029 | Un solo contrato vivo, `docs/contrato-api.md`, para todas las versiones; lo posterior a 0.1 se marca «desde 0.2» con su decisión. `docs/contratos-api-0.1.md` queda como página de traslado. | El orden del fotograma, los errores y las rutas son comunes a todas las versiones: dividir el contrato los duplicaría o obligaría a saltar entre documentos. Marcar la versión en cada función es lo que hace LÖVE. La página de traslado mantiene los enlaces de la bitácora, que solo admite entradas nuevas. | Aceptada |

## Decisiones bloqueantes o abiertas

| ID | Pregunta | Responsable de resolver | Límite |
| --- | --- | --- | --- |
| A-002 | ¿Cuál es el texto y alcance del permiso adicional a GPL-3.0-only? (borrador en `LICENSE.exception` y `docs/licencia.md`) | P00-07 | Antes de publicar código o paquete. |
| A-009 | ¿Es Fortín, un juego de defensa de torres, el tercer juego de referencia de 0.3? Diseño en `docs/diseno-defensa.md`. | Usuario (P03-02) | Antes de empezar P03-03. |
| A-010 | ¿Entra la física en 0.3? Propuesta: no, porque Fortín no la necesita; alternativa: una torre «Rebotador» como caso de uso (sección 10 del diseño). | Usuario (P03-07) | Antes de empezar P03-08. |

## Decisiones resueltas

| ID | Resolución | Evidencia |
| --- | --- | --- |
| A-001 | Distribución y versiones fijadas en D-010. | Instalación limpia y wheel `cp312 manylinux_x86_64` probados en Linux; Windows pendiente. |
| A-007 | Se mantiene D-020 para Invasores de PyPex 0.1: 4×8 enemigos, sin audio, barreras ni récord persistente. | Confirmación del usuario el 12 de diciembre de 2026; diseño y plan ajustados. El borrador ampliado se conservó para una fase futura. |
| A-008 | El segundo juego es un juego de plataformas: D-024. | Aprobación del usuario el 12 de diciembre de 2026; diseño en `docs/diseno-plataformas.md`. |
| A-005 | Límite de FPS y `dt` fijado en D-013. | `tests/test_run.py::test_clamp_dt_limits_long_pauses` (antes en `tests/test_lifecycle.py`). |
| A-006 | Reutilización de escenas y entidades fijada en D-015. | `tests/test_scenes.py::test_reusing_a_scene_restarts_and_rebinds_its_entities`; sustituida por D-022, prueba retirada. |
| A-004 | Carga de sprites, fuentes y texto fijada en D-016 y D-017. | `tests/test_assets.py` (15 pruebas); desde D-022, en `tests/test_graphics.py` y `tests/test_run.py`. |
| A-003 | Acceso avanzado fijado en D-018: `game.surface` y `game.pygame`. | `tests/test_advanced_access.py` (4 pruebas); sustituida por D-022: `px.graphics.get_surface()`, probada en `tests/test_graphics.py`. |

## Plantilla para una nueva decisión

```text
ID y título:
Fecha:
Estado: propuesta | aceptada | sustituida
Contexto:
Opciones consideradas:
Decisión:
Consecuencias:
Documentos y tareas afectados:
Evidencia o prueba:
```

No uses un registro de decisión para sustituir una prueba. Cuando una opción dependa del comportamiento de Pygame o de la ergonomía del juego, incorpora el resultado del prototipo.
