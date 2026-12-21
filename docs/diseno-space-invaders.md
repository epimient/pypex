# Invasores de PyPex — diseño del juego de referencia 0.1

**Estado:** cerrado para 0.1 el 12 de diciembre de 2026. Un cambio de reglas
requiere entrada nueva en `docs/bitacora.md` y, si afecta al alcance, una
decisión registrada en `docs/decisiones/README.md`.

## 1. Objetivo

Un arcade completo y corto que ejercite el motor de punta a punta: bucle,
pantallas con una variable de estado, teclado, sprites, texto, tiempo, colisión rectangular, puntuación y
reinicio. Está inspirado en los arcades de invasores, pero usa nombre, arte y
reglas propias. No copia recursos ni marcas de Space Invaders.

La partida debe durar entre dos y cinco minutos y entenderse sin tutorial
previo: mover, disparar, esquivar y volver a empezar.

## 2. Pantallas y flujo

```mermaid
flowchart LR
  Inicio -->|Espacio o Enter| Partida
  Partida -->|Victoria o derrota| Resultado
  Resultado -->|Espacio o Enter| Partida
  Inicio -->|Esc| Salir
  Partida -->|Esc| Salir
  Resultado -->|Esc| Salir
```

| Pantalla | Contenido | Acciones |
| --- | --- | --- |
| Inicio | Título, controles y “Pulsa Espacio para empezar”. | Espacio/Enter inicia; Esc cierra. |
| Partida | Marcador, vidas, nave, formación enemiga, proyectiles y fondo estelar. | Flechas o A/D, Espacio, Esc. |
| Resultado | “Victoria” o “Derrota”, puntuación final y opción de reiniciar. | Espacio/Enter reinicia; Esc cierra. |

No había pausa ni menú de opciones en 0.1. Desde el 21 de diciembre de 2026,
`escape` pone la pausa durante la partida y solo cierra el juego en la portada.

## 3. Controles

| Acción | Teclas |
| --- | --- |
| Mover a la izquierda | `left` o `a` |
| Mover a la derecha | `right` o `d` |
| Disparar | `space` |
| Empezar / reiniciar | `space` o `enter` |
| Pausa | `escape` |
| Salir | `escape` en la portada o cerrar la ventana |

El jugador dispara mientras la tecla está sostenida, pero solo puede existir
**una bala propia activa**. Mientras la bala siga en pantalla, un nuevo disparo
no hace nada. Esto simplifica el equilibrio y prueba `px.keyboard.is_down`.

## 4. Reglas

- Ventana de **640×480** píxeles lógicos.
- El jugador empieza con **3 vidas** en la parte inferior.
- La formación tiene **4 filas × 8 columnas = 32 enemigos**.
- La formación se mueve en horizontal. Al tocar un borde, desciende **16 px** y
  cambia de dirección.
- La velocidad horizontal base es **40 px/s** y aumenta un **5 %** por enemigo
  destruido, hasta un máximo de **3×**.
- Los enemigos disparan hacia abajo con un intervalo que baja de **1,2 s** a
  **0,5 s** según avanza la partida. Hay como máximo **4 balas enemigas**.
- Un impacto de bala enemiga resta una vida, limpia las balas enemigas, devuelve
  al jugador a su posición inicial y concede **1,0 s de invulnerabilidad**
  visible con parpadeo.
- Si las vidas llegan a 0, la partida termina en derrota.
- Si cualquier enemigo alcanza la línea de defensa del jugador, la partida
  termina en derrota.
- Si se destruyen los 32 enemigos, la partida termina en victoria.
- No hay fuego amigo, colisión entre enemigos ni colisión entre balas.
- La pantalla de resultado ignora Espacio/Enter durante **1,0 s** y solo
  entonces muestra “Pulsa Espacio para reiniciar”. Así quien sigue disparando
  al terminar la partida no se salta el resultado sin verlo.
- La colisión de las balas cubre todo su recorrido en el fotograma, para que una
  bala no atraviese un enemigo cuando el juego va lento.

## 5. Puntuación

| Fila (desde arriba) | Puntos por enemigo |
| --- | --- |
| 1 | 40 |
| 2 | 30 |
| 3 | 20 |
| 4 | 10 |

Máximo de la partida: **800 puntos** sin bonificaciones. La puntuación es solo
de la sesión: no se guarda en disco ni hay récord persistente en 0.1. El
resultado muestra los puntos conseguidos y las vidas restantes.

> Desde 0.7 el juego guarda el récord con `px.save` (D-056): se muestra en
> la portada, en el marcador y en el resultado, que avisa de «¡Nuevo
> récord!». Las reglas de la partida no cambian.

## 6. Disposición y colisión

| Elemento | Tamaño | Posición inicial | Zona de impacto |
| --- | --- | --- | --- |
| Jugador | 32×32 | Centro inferior, `y = 424` | 24×20 centrada |
| Enemigo | 24×24 | Filas desde `y = 80` cada 34 px; columnas cada 48 px, formación centrada (`x = 140`) | 20×18 centrada |
| Bala del jugador | 4×12 | Sale del centro de la nave | 4×12 |
| Bala enemiga | 6×10 | Sale del centro del enemigo | 6×10 |

- La línea de defensa está en `y = 440`; si el borde inferior de un enemigo la
  cruza, derrota.
- Las zonas de impacto se calculan con la posición y un margen; son algo menores que el
  sprite para que el juego sea justo.
- La colisión es **AABB** con coordenadas flotantes. Dos rectángulos que solo
  comparten borde **no** colisionan.
- El fondo es negro con 80 estrellas deterministas de 1–2 px; no hay desplazamiento.

## 7. Recursos

Todos los recursos serán originales y se generarán con Pygame, como en el
ejemplo mínimo. No se usan fuentes, sonidos ni imágenes de terceros.

| Recurso | Formato | Uso |
| --- | --- | --- |
| `player.png` | PNG 32×32 RGBA | Nave del jugador. |
| `enemy_top.png` | PNG 24×24 RGBA | Fila superior. |
| `enemy_mid.png` | PNG 24×24 RGBA | Filas centrales. |
| `enemy_bottom.png` | PNG 24×24 RGBA | Fila inferior. |
| `bullet_player.png` | PNG 4×12 RGBA | Disparo del jugador. |
| `bullet_enemy.png` | PNG 6×10 RGBA | Disparo enemigo. |
| Fuente | Fuente por defecto de Pygame | Marcador, vidas y pantallas. |
| Fondo | Dibujado por el juego | Estrellas deterministas. |
| Audio | Ninguno en 0.1; desde 0.2, tres efectos originales (`sounds/`: disparo, explosión, impacto) | Añadido con `px.audio` (D-023); ver `games/invaders/sounds/README.md`. |

Cada recurso llevará su origen en `games/invaders/assets/README.md`. El
generador será `games/invaders/assets/generate_assets.py`.

## 8. Estructura

```text
games/
  __init__.py
  invaders/
    __init__.py
    main.py          # todo el juego: reglas, estado y load/update/draw (D-022)
    assets/
      generate_assets.py
      README.md
      *.png
```

`main.py` se ejecuta con `python games/invaders/main.py`. El juego no importa
módulos internos del motor: usa solo la API pública de `pypex`.

## 9. Pruebas previstas

- Reglas: puntuación por fila, descenso y cambio de dirección de la formación,
  aumento de velocidad, límite de una bala propia, pérdida de vida, derrota por
  vidas o por línea de defensa, victoria y reinicio limpio.
- Colisión: intersección, contención, bordes que se tocan y coordenadas
  negativas.
- Integración: ejecutar Inicio → Partida → Resultado con eventos simulados sin
  pantalla (`tests/test_invaders.py`) y comprobar que Pygame se cierra.
- Manual: revisión visual, entrada física y cierre con el botón de la ventana.

## 10. Fuera de alcance en 0.1

- Audio y música.
- Barreras destructibles, mejoras, jefes y varios niveles.
- Récord persistente, pausa, opciones, ratón y mando.
- Animaciones complejas; solo parpadeo de invulnerabilidad y cambios de color.
- Tutorial dentro del juego; el tutorial escrito es P01-04.

## 11. Criterios de aceptación

1. El juego se inicia desde `python games/invaders/main.py`.
2. Se puede empezar, mover, disparar, perder vidas, ganar o perder y reiniciar.
3. La puntuación y las vidas visibles coinciden con las reglas anteriores.
4. Las colisiones usan la API pública de PyPex, sin tipos de Pygame en el juego.
5. Las pruebas automáticas cubren reglas, colisión e integración.
6. Los recursos son originales y su origen está documentado.
