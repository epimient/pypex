# Brinco — diseño del segundo juego de referencia (0.2)

**Estado:** aprobado por el usuario el 12 de diciembre de 2026 (P02-02,
A-008 resuelta en D-024). Las
cifras de este documento pueden ajustarse al implementar si una prueba de juego
lo justifica; cada cambio se registra en `docs/bitacora.md`.

## 1. Objetivo

Un juego de plataformas corto y completo que obligue a PyPex a ofrecer lo que
le falta en 0.2: **mapas de mosaicos, cámara, animaciones, colisiones contra el
escenario y sonido**. Igual que Invasores en 0.1, el juego decide la API: si
algo resulta incómodo de programar, se mejora el motor, no se esconde en el
juego.

Una partida dura entre tres y seis minutos y se entiende sin instrucciones:
correr, saltar, recoger monedas, evitar o pisar enemigos y llegar a la bandera.
Nombre, arte y sonidos son originales; no se copia ningún juego existente.

## 2. Pantallas y flujo

```mermaid
flowchart LR
  Inicio -->|Espacio o Enter| Nivel1[Nivel 1]
  Nivel1 -->|Bandera| Nivel2[Nivel 2]
  Nivel2 -->|Bandera| Nivel3[Nivel 3]
  Nivel3 -->|Bandera| Victoria
  Nivel1 & Nivel2 & Nivel3 -->|Sin vidas| Derrota
  Victoria & Derrota -->|Espacio o Enter, tras 1 s| Inicio
```

| Pantalla | Contenido | Teclas |
| --- | --- | --- |
| Inicio | Título «BRINCO», controles y «Pulsa Espacio para empezar». | Espacio/Enter empieza; Esc cierra. |
| Nivel | Escenario, personaje, monedas, enemigos, bandera y marcador fijo (puntos, monedas, vidas, nivel). | Movimiento, salto, Esc. |
| Nivel superado | Aviso «¡Nivel N superado!» durante 1,5 s sobre el nivel congelado; después carga el siguiente. | — |
| Victoria / Derrota | Resultado, puntos y monedas totales. Como en Invasores, ignora el reinicio durante 1,0 s. | Espacio/Enter vuelve al inicio; Esc cierra. |

Como en Invasores, las pantallas se distinguen con una variable `state`; el
motor no necesita escenas.

## 3. Controles

| Acción | Teclas |
| --- | --- |
| Correr a la izquierda / derecha | `left`/`a`, `right`/`d` |
| Saltar | `space`, `up` o `w` |
| Empezar / volver al inicio | `space` o `return` |
| Pausa | `escape` |
| Salir | `escape` en la portada o cerrar la ventana |

El salto usa `keypressed` (una vez por pulsación). Si se suelta la tecla de
salto mientras se sube, la velocidad vertical se reduce a la mitad: un toque da
un salto corto y mantenerla, uno alto.

Dos ayudas para que el control sea justo, habituales en el género:

- **Margen al borde:** se puede saltar hasta 0,1 s después de dejar el suelo.
- **Salto anticipado:** una pulsación hasta 0,1 s antes de aterrizar se recuerda
  y salta al tocar el suelo.

## 4. Movimiento

| Valor | Cantidad | Consecuencia |
| --- | --- | --- |
| Velocidad horizontal | 160 px/s, sin inercia | Control directo y fácil de probar. |
| Gravedad | 1500 px/s² | Cada fotograma avanza con la velocidad media (antes y después de la gravedad), para que el salto sea igual a 60 y a 10 FPS. |
| Velocidad de salto | 520 px/s hacia arriba | Altura máxima ≈ 90 px (2,8 mosaicos). |
| Caída máxima | 600 px/s | Con `dt = 0,1` cae 60 px en un fotograma: **más que un mosaico**, así que el motor debe resolver choques en pasos (P02-06). |
| Rebote al pisar un enemigo | 300 px/s hacia arriba | Permite encadenar. |

Con estas cifras el personaje avanza unos 3,5 mosaicos en un salto a la misma
altura y 2,7 mosaicos al subir 2 mosaicos. Por eso los niveles cumplen:
**huecos de 3 mosaicos como máximo y escalones de 2 mosaicos como máximo**.

## 5. Reglas

- **3 vidas** para toda la partida. Se pierde una al tocar un enemigo de lado o
  desde abajo, al tocar pinchos o al caer por debajo del nivel. El personaje
  reaparece al principio del nivel actual con 1,0 s de invulnerabilidad visible
  (parpadeo), conservando puntos y monedas. Los enemigos y monedas ya
  eliminados no vuelven.
- **Pisar a un enemigo** (el personaje cae y su borde inferior estaba por encima
  del centro del enemigo en el fotograma anterior) lo elimina y hace rebotar.
- **Enemigos:** caminan a 60 px/s y dan la vuelta al chocar con una pared o al
  llegar al borde de una plataforma; no caen.
- **Bandera:** tocarla supera el nivel. Al superar el nivel 3, victoria.
- Sin vidas, derrota.
- No hay contador de tiempo, plataformas móviles ni plataformas atravesables.

## 6. Puntuación

| Evento | Puntos |
| --- | --- |
| Moneda | 10 |
| Enemigo pisado | 50 |
| Nivel superado | 100 + 20 por cada vida restante |

La puntuación es solo de la partida; no se guarda en disco.

## 7. Niveles y mosaicos

- Mosaicos de **32×32 px**. Ventana de 640×480: **20×15 mosaicos** visibles.
- Cada nivel mide **15 mosaicos de alto** (el alto de la ventana) y entre **60
  y 100 de ancho**. La cámara solo se desplaza en horizontal.
- Los niveles son **archivos de texto**, un carácter por mosaico, para que se
  puedan editar con cualquier editor y leer en una prueba:

| Carácter | Significado |
| --- | --- |
| `.` | Vacío |
| `#` | Suelo sólido (hierba si no tiene otro sólido encima, tierra si lo tiene) |
| `B` | Bloque sólido de piedra |
| `^` | Pinchos: no son sólidos, quitan una vida |
| `o` | Moneda |
| `e` | Enemigo (posición inicial) |
| `P` | Inicio del personaje (exactamente uno) |
| `F` | Bandera (exactamente una) |

Ejemplo del principio del nivel 1 (las filas superiores vacías se omiten):

```text
........................................
........................................
.....................ooo................
.............o......BBBBB...............
..P.........###.......o.o.....e.....F...
#######..########...#################...
#######..########...#################...
```

En el ejemplo: huecos de 2 y 3 mosaicos; un escalón de 1 (`###`); la
plataforma de piedra está a 2 mosaicos del suelo (se alcanza de un salto) y
deja debajo un pasillo de 1 mosaico con dos monedas.

| Nivel | Ancho | Qué enseña |
| --- | --- | --- |
| 1 | 60 | Correr, saltar huecos de 1–2 mosaicos, recoger monedas. Un solo enemigo al final. |
| 2 | 80 | Enemigos que patrullan, pisarlos, escalones de 2 mosaicos, huecos de 3. |
| 3 | 100 | Pinchos, saltos precisos y grupos de enemigos. |

Un nivel es válido si tiene un `P` y un `F`, todas sus filas miden lo mismo y
mide 15 filas. Las reglas de huecos y escalones las comprueba
`tests/test_tilemap.py`; tras un hueco de 3 mosaicos el suelo sube 1 como
mucho (P02-07: el salto alcanza ≈ 100 px subiendo 1 y ≈ 85 subiendo 2, y
cruzar 3 mosaicos pide ≈ 80). Un bot recorre los tres niveles en
`tests/test_brinco.py`.

**Al implementar (P02-07):** el juego cambia `#` por `d` (tierra) para
dibujarla distinta, así que los caracteres sólidos son `#`, `d` y `B`.

## 8. Personajes, animaciones y zonas de impacto

| Elemento | Imagen | Animación | Zona de impacto |
| --- | --- | --- | --- |
| Personaje | Hoja de 6 fotogramas de 24×32 | quieto (1), correr (4, a 10 fps), saltar/caer (1); mira a izquierda o derecha | 18×30, centrada en horizontal y apoyada abajo |
| Enemigo | Hoja de 2 fotogramas de 32×32 | caminar (2, a 4 fps); mira hacia donde va | 26×24, apoyada abajo |
| Moneda | Hoja de 4 fotogramas de 16×16 | girar (4, a 8 fps) | 12×12 centrada |
| Bandera | 32×64 | ondear (2, a 3 fps) | 16×64 en el mástil |
| Mosaicos | 32×32: hierba, tierra, piedra, pinchos | — | sólidos: el mosaico entero; pinchos: 32×12 abajo |

Mirar a la izquierda **no** necesita imágenes extra: se dibuja la misma imagen
volteada.

**Aspecto (fijado en P02-05):** el personaje lleva gorro turquesa con pompón,
camiseta naranja y pantalón verde; el enemigo es un escarabajo morado; los
bloques `B` son de piedra gris; la meta es un banderín rosa en un poste de
madera. Se evitó a propósito el aspecto de juegos de plataformas conocidos
(gorra roja con visera, ladrillos rojos, mástil con bola dorada).

## 9. Lo que el motor debe ofrecer

Esta es la lista que guía P02-03 a P02-06. Las formas propuestas siguen a LÖVE
cuando LÖVE tiene un equivalente; la firma definitiva se decide y se registra
en cada tarea.

| Necesidad del juego | Tarea | Propuesta inicial |
| --- | --- | --- |
| Leer un nivel de texto y saber qué mosaico hay en cada celda | P02-03 | Funciones para cargar una rejilla desde texto y consultar o buscar caracteres (`P`, `F`, `e`). |
| Dibujar solo los mosaicos visibles | P02-03 | Recorrer la parte visible de la rejilla y usar `px.graphics.draw`. |
| Cámara que sigue al personaje sin mover el marcador | P02-04 | Como LÖVE: `px.graphics.push()`, `px.graphics.translate(dx, dy)` y `px.graphics.pop()`. |
| Animaciones desde una hoja de imágenes | P02-05 | Como LÖVE: recortes (`new_quad`) y un `draw` que acepte recorte y volteo horizontal. El tiempo de la animación lo lleva el juego. |
| Moverse sin atravesar suelo ni paredes, con cualquier `dt` | P02-06 | Mover un `Rect` contra las celdas sólidas, primero en `x` y luego en `y`, en pasos menores que un mosaico, e informar si tocó suelo, techo o pared. |
| Sonidos: salto, moneda, pisar, golpe, bandera | P02-01 | Ya disponible: `px.audio`. |

Lo que **no** se pide al motor: física general, pendientes, plataformas
móviles, editor de niveles ni formatos externos de mapas.

## 10. Recursos

Todo original, generado por scripts reproducibles como en Invasores:
`games/platformer/assets/generate_assets.py` para las imágenes (personaje,
enemigo, moneda, bandera, cuatro mosaicos) y
`games/platformer/sounds/generate_sounds.py` para cinco efectos (salto,
moneda, pisar, golpe, bandera). Sin música en 0.2. Fuente: la incluida en
Pygame. Cada carpeta lleva un `README.md` con el origen.

## 11. Estructura prevista

```text
games/
  platformer/
    main.py            # todo el juego, como Invasores
    levels/
      1.txt  2.txt  3.txt
    assets/
      generate_assets.py
      README.md
      *.png
    sounds/
      generate_sounds.py
      README.md
      *.wav
```

`main.py` se ejecuta con `python games/platformer/main.py` y solo usa la API
pública de `pypex`.

## 12. Pruebas previstas

- **Reglas:** puntos por moneda, enemigo y nivel; pérdida de vida por enemigo,
  pinchos y caída; pisar frente a chocar de lado; reaparición e invulnerabilidad;
  paso de nivel, victoria, derrota y reinicio.
- **Movimiento:** altura y alcance del salto dentro de un margen; salto corto al
  soltar; margen al borde y salto anticipado.
- **Colisiones:** no atravesar suelo ni paredes con `dt` de 0,016 a 0,1; quedar
  apoyado exactamente sobre el suelo; techo que corta el salto.
- **Niveles:** los tres archivos son válidos (sección 7).
- **Integración:** recorrer Inicio → Nivel 1 → … con eventos simulados.
- **Manual:** revisión visual, control con teclado real y escucha de sonidos.

## 13. Fuera de alcance en 0.2

Música, desplazamiento vertical, plataformas móviles o atravesables, pendientes,
objetos que se lanzan, jefes, puntos de control dentro del nivel, guardado,
editor de niveles, ratón y mando.

## 14. Criterios de aceptación

1. El juego se inicia con `python games/platformer/main.py`.
2. Se pueden jugar los tres niveles: correr, saltar, recoger monedas, pisar
   enemigos, perder vidas, ganar, perder y volver a empezar.
3. Los choques no fallan con ningún `dt` permitido.
4. El juego no usa Pygame directamente: mosaicos, cámara, animaciones,
   colisiones y sonido salen de la API pública de PyPex.
5. Las pruebas automáticas cubren reglas, movimiento, colisiones, niveles e
   integración.
6. Los recursos son originales y su origen está documentado.
