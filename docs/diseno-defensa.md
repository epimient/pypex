# Fortín — diseño del tercer juego de referencia (0.3)

**Estado:** aprobado por el usuario el 12 de diciembre de 2026 (D-030); la
física queda fuera de 0.3 (D-031), así que el Rebotador de la sección 10 no se
hará. Las cifras se pueden ajustar al implementar si
una prueba de juego lo justifica; cada cambio se registra en
`docs/bitacora.md`.

## 1. Objetivo

Un juego de defensa de torres corto y completo que obligue a PyPex a ofrecer lo
que le falta en 0.3: **ratón, búsqueda de caminos, partículas e interfaz**.
Igual que en 0.1 y 0.2, el juego decide la API: si algo resulta incómodo de
programar, se mejora el motor, no se esconde en el juego.

Una partida dura entre cinco y ocho minutos y se entiende con una frase:
**coloca torres para que los enemigos no lleguen al castillo**. Lo
característico es que las torres son obstáculos: al colocar una, los enemigos
buscan otro camino. El jugador puede alargar el recorrido a propósito, pero
nunca cerrarlo del todo.

Nombre, arte y sonidos son originales. No se copia ningún juego existente: ni
nombres de torres o enemigos, ni mapas, ni aspecto.

## 2. Pantallas y flujo

```mermaid
flowchart LR
  Inicio -->|Jugar| Mapa1[Mapa 1: preparación]
  Mapa1 -->|Empezar oleada| Oleada
  Oleada -->|Oleada superada| Mapa1
  Oleada -->|Quinta oleada superada| Mapa2[Mapa 2]
  Mapa2 -->|Quinta oleada superada| Victoria
  Oleada -->|Castillo sin vidas| Derrota
  Oleada & Mapa1 & Mapa2 -->|Esc| Pausa
  Pausa -->|Continuar| Oleada
  Victoria & Derrota -->|Volver al inicio| Inicio
```

| Pantalla | Contenido | Ratón y teclas |
| --- | --- | --- |
| Inicio | Título «FORTÍN», una frase de ayuda y los botones **Jugar** y **Salir**. | Clic, o flechas y Enter, en los botones; Esc cierra. |
| Preparación | El mapa sin enemigos. Se colocan y venden torres. El panel muestra el oro, las vidas del castillo, la oleada («Oleada 2 de 5») y el botón **Empezar oleada**. | Clic izquierdo coloca y clic derecho vende; Espacio empieza la oleada. |
| Oleada | Los enemigos entran por las casillas de salida. Se pueden seguir colocando y vendiendo torres. El botón **×2** dobla la velocidad del juego. | Igual que en preparación; Esc pausa. |
| Pausa | El mapa congelado bajo un velo, con los botones **Continuar**, **Reiniciar mapa** y **Volver al inicio**. | Clic, o flechas y Enter; Esc continúa. |
| Mapa superado | Aviso «¡Mapa 1 superado!» durante 2 s y después el mapa siguiente. | — |
| Victoria / Derrota | Resultado, enemigos derrotados y puntos, con el botón **Volver al inicio**. Como en Invasores y Brinco, no responde durante 1,0 s. | Clic, Enter o Esc. |

Como en los juegos anteriores, las pantallas se distinguen con una variable
`state` y el motor no necesita escenas. Todo lo que se hace con el ratón tiene
también una tecla en las pantallas de juego, para quien prefiera el teclado.

## 3. Controles

| Acción | Ratón | Teclado |
| --- | --- | --- |
| Elegir torre | Clic en su botón del panel | `1` Ballesta, `2` Bombarda |
| Colocar torre | Clic izquierdo en una casilla libre | — |
| Vender torre | Clic derecho sobre ella | — |
| Empezar oleada | Botón **Empezar oleada** | `space` |
| Velocidad ×2 | Botón **×2** (activa o desactiva) | `f` |
| Pausa | — | `escape` |

Con una torre elegida, la casilla bajo el puntero muestra una **vista previa**:
la torre semitransparente y su círculo de alcance, en verde si se puede colocar
y en rojo si no, con el motivo en el panel («No hay oro», «Bloquearía el
camino», «Casilla ocupada»).

## 4. Mapa y caminos

- Mosaicos de **32×32 px**. El mapa ocupa **20×13 casillas** (640×416 px) y
  cabe entero en la ventana de 640×480: **no hay cámara**. Las dos filas de
  abajo (64 px) son el panel.
- Los mapas son **archivos de texto**, como en Brinco:

| Carácter | Significado | ¿Se pasa? | ¿Se construye? |
| --- | --- | --- | --- |
| `.` | Hierba | Sí | Sí |
| `#` | Roca | No | No |
| `~` | Agua | No | No |
| `S` | Salida de enemigos (borde del mapa) | Sí | No |
| `C` | Castillo (una casilla) | Meta | No |
| `T` | Torre (la pone el juego al construir) | No | — |

- Los enemigos se mueven entre **centros de casilla** en 4 direcciones (sin
  diagonales), siguiendo el camino más corto desde su casilla hasta `C`, que
  devuelve el motor.
- **Al colocar o vender una torre**, cada enemigo recalcula su camino desde la
  casilla hacia la que se dirige, así que nunca da media vuelta en mitad de
  una casilla.
- **No se puede cerrar el camino:** antes de colocar una torre, el juego
  comprueba que sigue existiendo un camino desde cada `S` hasta `C`. Si no, la
  torre no se coloca y se avisa.
- Tampoco se puede colocar una torre en una casilla ocupada por un enemigo.
- Si hay varios caminos igual de cortos, el motor elige siempre el mismo, para
  que el juego sea predecible y se pueda probar.

Ejemplo del mapa 1, con una salida a la izquierda y el castillo a la derecha:

```text
####################
#..................#
#..####......###...#
#.....#......#.....#
#.....#..~~..#.....#
S.....#..~~........C
#.....#..~~..#.....#
#.....#......#.....#
#..####......###...#
#..................#
#.......####.......#
#..................#
####################
```

El mapa 2 tiene **dos salidas** (izquierda y arriba) y un castillo en la
esquina inferior derecha, para que el jugador tenga que defender dos frentes.

## 5. Enemigos

| Enemigo | Vida | Velocidad | Oro al derrotarlo | Daño al castillo | Aspecto |
| --- | --- | --- | --- | --- | --- |
| Caracol | 6 | 40 px/s | 5 | 1 | Concha naranja en espiral |
| Liebre | 3 | 85 px/s | 4 | 1 | Gris y estilizada, orejas largas |
| Jabalí | 20 | 30 px/s | 15 | 3 | Marrón oscuro, grande |

Todos tienen una **barra de vida** encima cuando han recibido daño. Al llegar
al castillo restan vidas y desaparecen. Al ser derrotados sueltan una pequeña
nube de partículas de su color y un «+5» que sube y se desvanece.

## 6. Torres

| Torre | Coste | Alcance | Recarga | Disparo | Venta |
| --- | --- | --- | --- | --- | --- |
| Ballesta | 20 de oro | 96 px (3 casillas) | 0,6 s | Virote rápido (400 px/s) que sigue a un enemigo; 2 de daño | 10 |
| Bombarda | 40 de oro | 128 px (4 casillas) | 1,6 s | Bala lenta (200 px/s) hacia el punto donde estaba el enemigo; 3 de daño a todos en 40 px; explosión de partículas | 20 |

- **Objetivo:** cada torre dispara al enemigo de su alcance **más avanzado**
  (al que le queda menos camino hasta el castillo).
- Las torres no giran. El cañón de la Bombarda se voltea con `flip_x` para
  mirar a izquierda o derecha, así que no hace falta rotar imágenes.
- Si su enemigo muere antes de que llegue, el virote de la Ballesta
  desaparece. La bala de la Bombarda explota igualmente al llegar a su punto.
- No hay mejoras de torres en 0.3.

## 7. Oleadas, oro y puntos

- **Oro inicial:** 60 en cada mapa (tres ballestas). **+10** al superar cada
  oleada.
- **Vidas del castillo:** 10 por mapa. Con 0 vidas, derrota.
- Los enemigos de una oleada salen de uno en uno, cada **1,2 s**. Con dos
  salidas se reparten de forma alterna.
- Una oleada termina cuando no quedan enemigos por salir ni en el mapa. Se pasa
  a preparación con el oro de bonificación.

| Oleada | Mapa 1 | Mapa 2 (vida de los enemigos ×1,5) |
| --- | --- | --- |
| 1 | 6 caracoles | 8 caracoles |
| 2 | 8 caracoles, 2 liebres | 6 caracoles, 6 liebres |
| 3 | 10 liebres | 12 liebres, 2 jabalíes |
| 4 | 8 caracoles, 2 jabalíes | 10 caracoles, 4 jabalíes |
| 5 | 6 caracoles, 6 liebres, 4 jabalíes | 10 caracoles, 10 liebres, 6 jabalíes |

**Puntos:** 10 por enemigo derrotado (30 por jabalí) y, al superar cada mapa,
50 por cada vida que le queda al castillo. La puntuación no se guarda en
disco.

Las cifras son un punto de partida. En P03-08 un **bot** que coloca torres con
una estrategia fija comprobará que los dos mapas se pueden ganar y que no se
ganan sin colocar torres. Los ajustes se anotarán aquí.

## 8. Interfaz

El panel inferior (640×64) contiene, de izquierda a derecha:

| Zona | Contenido |
| --- | --- |
| Torres | Dos botones con el dibujo y el coste de cada torre. El elegido aparece resaltado; si no hay oro suficiente, aparece apagado. |
| Estado | Oro, vidas del castillo y «Oleada N de 5». |
| Mensaje | El motivo por el que no se puede colocar, o una ayuda corta. |
| Acciones | **Empezar oleada** (solo en preparación) y **×2**. |

Un **botón** es un `Rect` con texto centrado y tres aspectos: normal, con el
puntero encima y pulsado. Se activa al **soltar** el botón del ratón dentro
de él, como en la mayoría de los programas. Esto se programa en el juego (unas
pocas funciones), no en el motor, y el tutorial lo enseña.

## 9. Partículas

| Efecto | Cuándo | Partículas |
| --- | --- | --- |
| Explosión | Llega una bala de Bombarda | 30, naranjas y amarillas, rápidas, 0,4–0,7 s |
| Polvo | Muere un enemigo | 12 del color del enemigo, lentas, 0,3–0,5 s |
| Chispas | Un enemigo llega al castillo | 16, blancas y rojas, 0,3 s |
| Construcción | Se coloca una torre | 10 marrones que caen, 0,3 s |

Cada partícula tiene posición, velocidad, vida y color. Se desvanece al final
de su vida y no choca con nada.

## 10. Lo que el motor debe ofrecer

Esta lista guía P03-03 a P03-07. Las formas propuestas siguen a LÖVE cuando
LÖVE tiene un equivalente; la firma definitiva se decide y se registra en cada
tarea.

| Necesidad del juego | Tarea | Propuesta inicial |
| --- | --- | --- |
| Saber dónde está el puntero y reaccionar a clics | P03-03 | `px.mouse.get_position()`, `px.mouse.is_down(1)` y las funciones del juego `mousepressed(x, y, button)` y `mousereleased(x, y, button)`. Botones: 1 izquierdo, 2 derecho, 3 central, como en LÖVE. |
| Círculo de alcance y líneas | P03-03 | `px.graphics.circle(mode, x, y, radius)` y `px.graphics.line(x1, y1, x2, y2)`, con transparencia y cámara. |
| Camino más corto entre casillas | P03-04 | `level.find_path(start, goal, solid)`: lista de `(col, row)` desde `start` hasta `goal`, ambos incluidos, en 4 direcciones; `None` si no hay camino; desempate fijo. |
| Partículas | P03-05 | Un emisor al estilo de `love.graphics.newParticleSystem`, pero más simple: crear con colores y rangos de velocidad y vida, `emit(n, x, y)`, `update(dt)` y dibujarlo. |
| Texto centrado en un botón | P03-06 | Ya es posible con `Font.measure`. Si resulta incómodo: `px.graphics.printf(text, x, y, width, align)`, como en LÖVE. |
| Casilla bajo el puntero | — | Ya disponible: `level.cell_at(x, y)`. Sin cámara no hace falta convertir coordenadas. |
| Sonidos | — | Ya disponible: `px.audio`. |

Lo que **no** se pide al motor: física, rotación de imágenes, cámara, botones o
menús ya hechos, sistemas de componentes, ni caminos en 8 direcciones o con
coste por casilla.

**Física (P03-07).** Fortín no la necesita: los enemigos siguen casillas y los
disparos persiguen un punto. Se propone no incluirla en 0.3 y registrarlo
como decisión. Si el usuario quiere probarla, la forma más barata sería una
tercera torre, el **Rebotador**, que lanza bolas que rebotan en rocas y
torres. Exigiría un alcance de física (velocidades, rebotes contra `Rect` y
mosaicos) que hoy no tiene otro caso de uso.

## 11. Recursos

Todo original, generado por scripts reproducibles como en Invasores y Brinco:

- **Imágenes** (`assets/generate_assets.py`):
  - Mosaicos de 32×32: hierba, roca, agua (2 fotogramas), salida y castillo.
  - Torres de 32×32: Ballesta y Bombarda.
  - Hojas de 24×24 de los tres enemigos, con 2 fotogramas.
  - Virote y bala.
  - Iconos de los botones.
- **Sonidos** (`sounds/generate_sounds.py`), siete efectos:
  - Colocar, vender y «no se puede».
  - Disparo de ballesta y explosión.
  - Golpe al castillo e inicio de oleada.
- **Fuente:** la incluida en Pygame. Cada carpeta lleva un `README.md` con el
  origen.

## 12. Estructura prevista

```text
games/
  defense/
    main.py            # todo el juego, como Invasores y Brinco
    maps/
      1.txt  2.txt
    assets/
      generate_assets.py
      README.md
      *.png
    sounds/
      generate_sounds.py
      README.md
      *.wav
```

`main.py` se ejecuta con `python games/defense/main.py` y solo usa la API
pública de `pypex`.

## 13. Pruebas previstas

- **Reglas:**
  - Coste, venta y oro de cada enemigo.
  - Vidas del castillo y fin de oleada.
  - Paso de mapa, victoria, derrota, pausa y reinicio.
- **Caminos:**
  - Los enemigos rodean una torre nueva.
  - Colocar una torre que cerraría el camino se rechaza.
  - El camino es siempre el mismo para el mismo mapa.
  - Nunca se da media vuelta en mitad de una casilla.
- **Torres:**
  - Alcance y elección del enemigo más avanzado.
  - Daño en área de la Bombarda.
  - El virote desaparece si muere su enemigo.
- **Interfaz:**
  - Clic y suelta sobre un botón.
  - Vista previa verde o roja con su motivo.
  - Atajos de teclado.
- **Mapas:** los dos archivos son válidos (20×13, al menos una `S`, una `C` y
  un camino entre ellas).
- **Integración:**
  - Un bot gana los dos mapas.
  - Sin torres se pierde.
  - Recorrido Inicio → Mapa 1 → … con eventos de ratón simulados.
- **Manual:** revisión visual, ratón real y escucha de sonidos.

## 14. Fuera de alcance en 0.3

Mejoras de torres, más de dos tipos de torre (salvo el Rebotador si se decide
incluir física), enemigos voladores, caminos en diagonal, cámara, música,
guardado, editor de mapas, mando y pantalla táctil.

## 15. Criterios de aceptación

1. El juego se inicia con `python games/defense/main.py`.
2. Se pueden jugar los dos mapas con ratón: colocar y vender torres, ver a los
   enemigos cambiar de camino, pausar, ganar, perder y volver a empezar.
3. No se puede cerrar el camino, y ningún enemigo se queda atascado.
4. El juego no usa Pygame directamente: ratón, caminos, partículas, formas y
   sonido salen de la API pública de PyPex.
5. Las pruebas automáticas cubren reglas, caminos, torres, interfaz, mapas e
   integración.

## 16. Ajustes al implementar (P03-08)

Las cifras de las secciones 5 a 7 no cambiaron: el bot de las pruebas gana los
dos mapas con ellas (pierde 0–2 vidas según el `dt`) y sin torres se pierde en
la primera oleada del mapa 1. Lo que sí cambió respecto al diseño:

| Punto | Diseño | Implementado | Motivo |
| --- | --- | --- | --- |
| Vista previa | Torre semitransparente | Torre opaca con un velo verde o rojo encima | `px.graphics.draw` no aplica la transparencia de `set_color` a los sprites, y el juego no lo necesitaba lo bastante como para cambiar el motor. |
| Iconos de los botones | Imágenes aparte | Las propias imágenes de las torres | Bastan, y es un archivo menos por torre. |
| Bloqueo del camino | Comprobar cada salida | También cada enemigo en el mapa | Una torre podía encerrar a un enemigo en un rincón aunque las salidas siguieran abiertas; ahora se rechaza («Bloquearía el camino.»). |
| Coste de esa comprobación | — | Si la casilla no está en el camino de nadie, no se busca | La vista previa la hace en cada fotograma; así cuesta 0,26 ms de media y 2,7 ms en el peor caso medido. |
| ×2 y `Espacio` | ×2 solo durante la oleada | ×2 en preparación y oleada | Más sencillo de explicar y de programar. |
| Recursos | Sección 11 | `water1.png` y `water2.png` en vez de una hoja; enemigos con nombre en español | `map.draw` usa un sprite por carácter. |


## Desde 0.5: organizado en escenas

El 13 de diciembre de 2026 (P05-04) Fortín se repartió en escenas (`titulo`,
`partida`, `pausa`, `mapa_superado`, `resultado`) y módulos compartidos
(`datos`, `recursos`, `estado`, `interfaz`), sin cambiar reglas ni cifras. El
único cambio visible es que el título dibuja el mapa 1 sin el panel inferior.
Detalles y medidas en [`diseno-escenas.md`](diseno-escenas.md), sección 5.
