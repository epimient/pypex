# The Blood Hunt

Juego de supervivencia contra hordas infinitas (desde 0.10). Eres el último
cazador de la Orden del Último Sol y la noche no se acaba: los habitantes de
Black Hollow vienen a por ti, cada vez más y más fuertes. No se puede ganar;
la cacería termina cuando caes, y lo que cuenta es cuánto aguantaste, cuántos
abatiste y tu puntuación en el Salón de los Cazadores.

```bash
python games/blood/main.py
```

Hay un [tutorial](../../docs/tutorial/blood.md) que construye su núcleo en seis
pasos. Se juega con teclado y ratón o entero con mando. `F11` pone y quita la
pantalla completa; también está en Opciones, y el juego la recuerda.

El diseño completo está en
[`THE_BLOOD_HUNT_DOCUMENTO_MAESTRO.md`](THE_BLOOD_HUNT_DOCUMENTO_MAESTRO.md).
Esta primera versión es el corte vertical de ese documento: un mapa, dos armas, ocho
criaturas, la Luna de Sangre, las mejoras, los resultados y el Salón.

| Acción | Teclado y ratón | Mando |
| --- | --- | --- |
| Moverse | `W` `A` `S` `D` o flechas | palanca izquierda |
| Apuntar | ratón | palanca derecha (si está quieta, hacia donde caminas) |
| Espada (corte en arco) | botón izquierdo | gatillo derecho |
| Ballesta (virote) | botón derecho | gatillo izquierdo |
| Esquivar (cuesta aguante) | `Espacio` | `A` |
| Recargar la ballesta | `R` (también recarga sola al vaciarse) | `X` |
| Elegir mejora | `1` `2` `3`, flechas y `Enter`, o clic | cruceta o palanca y `A` |
| Pausa, con Opciones y los controles | `Escape` | `Start` |
| Menús | flechas, `Enter`, `Escape`, ratón | cruceta o palanca izquierda, `A`, `B` |
| Pantalla completa | `F11` o Opciones | Opciones |

## Reglas

- **Puntos:** cada criatura da sus puntos base × el multiplicador de la racha ×
  el del acontecimiento, redondeado hacia abajo. Cada minuto vivo suma 100 sin
  multiplicar.
- **Racha:** cada baja la alarga; si pasan 4 s sin bajas, se rompe y el
  multiplicador vuelve a ×1 sin quitar puntos. Rangos: 5 ×1,2, 10 ×1,5, 25 ×2,
  50 ×3, 100 ×5, 200 ×7, 500 ×10 y 1000 ×15. El narrador anuncia cada rango una
  vez.
- **Luna de Sangre:** a los 3 min y luego cada 3,5–5 min, durante 60 s. Los
  puntos valen el doble y la horda crece un 50 %.
- **Experiencia:** las criaturas sueltan gemas; al subir de nivel el juego se
  detiene y eliges una de tres mejoras. A veces cae un frasco que cura 25.
- **Horda:** el primer minuto solo hay aldeanos; luego llegan murciélagos
  (minuto 1), acechadores y monjes (2), rastreros y desollados (5), y desde el
  minuto 4, cada 3 minutos, un barón. Los desollados y los barones avisan antes de atacar:
  hay tiempo para esquivar.
- **Salón:** guarda cada cacería terminada (con `px.save`, en
  `salon.json`). Clasifica por puntos y desempata por tiempo vivo, por bajas y
  por la partida más antigua. Una partida abandonada queda en el historial,
  pero no clasifica.

| Criatura | Puntos | Qué hace |
| --- | --- | --- |
| Aldeano, aldeana | 10 | Camina hacia ti. |
| Murciélago | 15 | Vuela en zigzag. |
| Monje caído | 25 | Más resistente. |
| Rastrero | 30 | Rápido y bajo. |
| Acechador | 50 | Te rodea por un lado. |
| Desollado | 150 | Lento y enorme; levanta los brazos y golpea en área. |
| Barón | 500 | Élite: se agacha y carga en línea recta. |

## Archivos

| Archivo | Qué hace |
| --- | --- |
| `main.py` | Abre la ventana (640×360 ×2), carga recursos y ajustes y va a la portada; `F11` y la palanca izquierda en los menús. |
| `datos.py` | Todos los números del juego: cazador, armas, criaturas, horda, rachas, títulos y mejoras. |
| `reglas.py` | Lógica pura, sin dibujo: racha, puntos, horda, mejoras y narrador. |
| `registro.py` | El Salón: guardar, clasificar, desempatar y paginar. |
| `estado.py` | Ajustes del jugador (pantalla completa, volumen, temblor, destellos, frases). |
| `recursos.py`, `interfaz.py` | Imágenes, sonidos, letra y piezas de menú compartidas. |
| `mundo.py` | Black Hollow: casillas sólidas, edificios, antorchas; se dibuja una vez en un canvas. |
| `caceria.py` | La escena de juego. |
| `animacion.py` | Qué hace cada figura (quieto, caminar, atacar, disparar, herido, esquivar, caer) y cómo se dibuja. |
| `mejora.py`, `pausa.py`, `resultado.py` | Escenas encima de la cacería. |
| `titulo.py`, `salon.py`, `archivo.py`, `opciones.py` | Portada, Salón, bestiario y arsenal, y opciones. |

La luz se hace con un canvas oscuro al que se suman manchas de luz en modo
`"add"`; después se multiplica sobre el mapa. Las criaturas se dibujan
encima de la oscuridad para que siempre se vean.

## Lo que falta del documento

El Bosque de los Condenados y el Castillo Carmesí (aparecen como «EN
PREPARACIÓN»), las otras cuatro armas, los jefes y el resto del bestiario, y
las mutaciones de la horda.

## Animación

Cada figura tiene tiras de fotogramas en `assets/anim`: 112 en total. El
cazador, con cada arma, está quieto, camina, ataca o dispara, recibe golpes,
esquiva y cae; las criaturas caminan (el murciélago aletea), reciben golpes y
mueren, y el desollado y el barón preparan el golpe y embisten. Se dibujan
cinco direcciones (de frente, 3/4 de frente, perfil, 3/4 de espaldas y de
espaldas) y las tres de la izquierda se obtienen volteando las de la derecha:
ocho en total. El cazador mira hacia donde apunta y las criaturas, hacia el
cazador.

Si falta una tira, el juego usa la dirección más parecida y, si no hay
ninguna, anima por partes la imagen fija: el cuerpo respira, se balancea, se
echa atrás al golpear, se dobla al recibir un golpe y cae, y las piernas dan
pasos. Cómo preparar las tiras está en
[`assets/README.md`](assets/README.md#animaciones) y la lista completa en
[`assets/ANIMACIONES.md`](assets/ANIMACIONES.md).
