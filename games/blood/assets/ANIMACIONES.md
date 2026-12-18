# Lista de animaciones de The Blood Hunt

Esta hoja enumera **cada archivo** que hay que generar para que todas las figuras del juego
estén animadas y el cazador mire en las ocho direcciones. Marca la casilla ☐ de cada tira
cuando la tengas.

No hace falta generarlo todo de una vez. Cada tira que falte se sustituye por la de la dirección
más parecida y, si no hay ninguna, por la animación por partes que el juego ya tiene. Puedes
empezar por la prioridad 1, ver cómo queda y seguir.

## Cómo se usa cada archivo

1. Genera la tira y guárdala en `games/blood/assets/anim_src/` con el nombre exacto de la tabla.
2. Desde la raíz del repositorio, ejecuta:

   ```bash
   python games/blood/assets/make_animations.py
   ```

   El programa la limpia y la reduce a la altura de la figura del juego, alinea los pies de
   todos los fotogramas y la guarda en `assets/anim/`. Si un nombre está mal, lo dice y la salta.
3. Abre el juego: la animación ya está puesta.

El nombre siempre es `<figura>_<acción>_<dirección>_<fotogramas>.png`.

## Reglas para todas las tiras

- **Una fila de celdas iguales.** Una tira de 4 fotogramas son 4 celdas del mismo tamaño, una
  al lado de otra, sin separadores. Celdas cuadradas de unos 256×256 px están bien; el
  programa las reduce.
- **Fondo transparente.** Si el generador no lo da, usa un fondo **magenta plano** (`#FF00FF`):
  el programa lo quita. Nada de cuadros grises y blancos «de transparencia» pintados.
- **La misma vista y escala que la lámina actual**: cenital en 3/4, como en
  `docs/blood/assets_powers.png` y `docs/blood/bestiario.png`. La figura debe tener el mismo tamaño
  en todos los fotogramas y en todas las tiras de esa figura.
- **Los pies a la misma altura** en todos los fotogramas, salvo cuando salta o cae.
- **Sin efectos ni extras.** No dibujes los cortes de la espada, los virotes, la sangre, las
  sombras en el suelo, el texto ni los marcos: el juego los pone por su cuenta.
- **El mismo personaje.** Adjunta siempre su imagen de referencia y pide que no cambie el
  sombrero, la ropa, los colores ni las proporciones. Revisa cada tira antes de guardarla: el
  generador suele cambiar detalles de un fotograma a otro.
- **Solo se dibuja hacia la derecha.** Las tres direcciones de la izquierda son las de la
  derecha volteadas: con 5 direcciones dibujadas se mira hacia las 8.

### Direcciones

| Dirección | Cómo se ve | Se usa también, volteada, para |
| --- | --- | --- |
| `down` | de frente, mirando a la cámara | — |
| `downright` | 3/4 de frente, girado a la derecha (como la lámina actual) | abajo a la izquierda |
| `right` | de perfil, hacia la derecha | izquierda |
| `upright` | 3/4 de espaldas, girado a la derecha | arriba a la izquierda |
| `up` | de espaldas | — |

### Texto para el generador de imágenes

Adjunta la imagen de referencia de la figura y cambia lo que va entre `< >`:

> Usando este personaje como referencia exacta (mismo diseño, ropa, colores y proporciones),
> crea una tira de sprites pixel art de **<N> fotogramas en una sola fila**, cada uno en una
> celda cuadrada del mismo tamaño. Vista cenital 3/4, personaje visto **<cómo se ve>**.
> Animación: **<qué muestra, fotograma a fotograma>**. Fondo transparente (si no puedes, magenta
> plano #FF00FF). Sin sombra en el suelo, sin efectos de arma, sin texto ni marcos. El mismo
> tamaño en todos los fotogramas y los pies a la misma altura.

### Prioridades

1. **Imprescindible.** Es lo que más se ve: el cazador caminando y quieto en las cinco
   direcciones, y las criaturas caminando de perfil y muriendo.
2. **Recomendado.** Los ataques del cazador y las criaturas en diagonal.
3. **Completo.** El resto de direcciones y acciones cortas.

## El cazador

Referencia: el cazador de `docs/blood/assets_powers.png`. Con espada usa la primera figura de
arriba a la izquierda; con ballesta, la segunda.

El juego muestra el arma que usaste por última vez. Por eso quieto, caminar, atacar y disparar
van por arma; herido, esquivar y caer valen para las dos (`hunter_…`).

### Con espada, quieto (4 fotogramas)

Respira despacio; el abrigo y el ala del sombrero se mueven un poco. Espada en la mano, bajada. Se repite en bucle.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `hunter_sword_idle_down_4.png` | 4 | de frente | 1 |
| ☑ | `hunter_sword_idle_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 1 |
| ☑ | `hunter_sword_idle_right_4.png` | 4 | de perfil, hacia la derecha | 1 |
| ☑ | `hunter_sword_idle_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 1 |
| ☑ | `hunter_sword_idle_up_4.png` | 4 | de espaldas | 1 |

### Con espada, caminando (6 fotogramas)

Un ciclo completo de pasos: 1 contacto con el pie derecho, 2 apoyo, 3 paso, 4 contacto con el pie izquierdo, 5 apoyo, 6 paso. Se repite en bucle.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `hunter_sword_walk_down_6.png` | 6 | de frente | 1 |
| ☑ | `hunter_sword_walk_downright_6.png` | 6 | 3/4 de frente, hacia la derecha | 1 |
| ☑ | `hunter_sword_walk_right_6.png` | 6 | de perfil, hacia la derecha | 1 |
| ☑ | `hunter_sword_walk_upright_6.png` | 6 | 3/4 de espaldas, hacia la derecha | 1 |
| ☑ | `hunter_sword_walk_up_6.png` | 6 | de espaldas | 1 |

### Con espada, ataque (4 fotogramas)

1 echa la espada atrás, 2 empieza el tajo, 3 tajo completo con el brazo extendido, 4 recupera la guardia. Sin el arco de luz del corte.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `hunter_sword_attack_down_4.png` | 4 | de frente | 2 |
| ☑ | `hunter_sword_attack_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 2 |
| ☑ | `hunter_sword_attack_right_4.png` | 4 | de perfil, hacia la derecha | 2 |
| ☑ | `hunter_sword_attack_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 2 |
| ☑ | `hunter_sword_attack_up_4.png` | 4 | de espaldas | 2 |

### Con ballesta, quieto (4 fotogramas)

Respira; ballesta en las dos manos, apuntando hacia abajo. Bucle.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `hunter_crossbow_idle_down_4.png` | 4 | de frente | 1 |
| ☑ | `hunter_crossbow_idle_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 1 |
| ☑ | `hunter_crossbow_idle_right_4.png` | 4 | de perfil, hacia la derecha | 1 |
| ☑ | `hunter_crossbow_idle_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 1 |
| ☑ | `hunter_crossbow_idle_up_4.png` | 4 | de espaldas | 1 |

### Con ballesta, caminando (6 fotogramas)

Ciclo de pasos como con la espada, con la ballesta sujeta delante. Bucle.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `hunter_crossbow_walk_down_6.png` | 6 | de frente | 1 |
| ☑ | `hunter_crossbow_walk_downright_6.png` | 6 | 3/4 de frente, hacia la derecha | 1 |
| ☑ | `hunter_crossbow_walk_right_6.png` | 6 | de perfil, hacia la derecha | 1 |
| ☑ | `hunter_crossbow_walk_upright_6.png` | 6 | 3/4 de espaldas, hacia la derecha | 1 |
| ☑ | `hunter_crossbow_walk_up_6.png` | 6 | de espaldas | 1 |

### Con ballesta, disparo (3 fotogramas)

1 apunta, 2 dispara con un pequeño retroceso, 3 recupera. Sin el virote.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `hunter_crossbow_shoot_down_3.png` | 3 | de frente | 2 |
| ☑ | `hunter_crossbow_shoot_downright_3.png` | 3 | 3/4 de frente, hacia la derecha | 2 |
| ☑ | `hunter_crossbow_shoot_right_3.png` | 3 | de perfil, hacia la derecha | 2 |
| ☑ | `hunter_crossbow_shoot_upright_3.png` | 3 | 3/4 de espaldas, hacia la derecha | 2 |
| ☑ | `hunter_crossbow_shoot_up_3.png` | 3 | de espaldas | 2 |

### Herido (las dos armas) (2 fotogramas)

1 se dobla hacia atrás por el golpe, con una mueca; 2 se recompone.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `hunter_hurt_down_2.png` | 2 | de frente | 3 |
| ☑ | `hunter_hurt_downright_2.png` | 2 | 3/4 de frente, hacia la derecha | 3 |
| ☑ | `hunter_hurt_right_2.png` | 2 | de perfil, hacia la derecha | 3 |
| ☑ | `hunter_hurt_upright_2.png` | 2 | 3/4 de espaldas, hacia la derecha | 3 |
| ☑ | `hunter_hurt_up_2.png` | 2 | de espaldas | 3 |

### Esquiva (las dos armas) (4 fotogramas)

Una voltereta en la dirección en que mira: 1 se agacha, 2 rueda, 3 sigue rodando, 4 se levanta.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `hunter_dodge_down_4.png` | 4 | de frente | 3 |
| ☑ | `hunter_dodge_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 3 |
| ☑ | `hunter_dodge_right_4.png` | 4 | de perfil, hacia la derecha | 3 |
| ☑ | `hunter_dodge_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 3 |
| ☑ | `hunter_dodge_up_4.png` | 4 | de espaldas | 3 |

### Muerte (5 fotogramas)

Solo de perfil; hacia la izquierda se voltea. 1 se tambalea, 2 cae de rodillas, 3 se desploma, 4 rebota en el suelo, 5 tendido e inmóvil. El último fotograma se queda en pantalla.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `hunter_dead_right_5.png` | 5 | de perfil, hacia la derecha | 1 |

## Las criaturas

Referencia: cada criatura de `docs/blood/bestiario.png`. Persiguen al cazador desde cualquier
lado, así que caminan en las cinco direcciones. Herida y muerte van solo de perfil.

Al morir, el juego hunde el último fotograma en el suelo: termina la tira con la criatura
tendida.

### Aldeano (`villager`)

- **Caminar** (`walk`, 4 fotogramas, bucle): Camina encorvado, arrastrando los pies, con los brazos hacia delante.
- **Herida** (`hurt`, 2 fotogramas): 1 retrocede por el golpe, 2 se recompone.
- **Muerte** (`dead`, 4 fotogramas): 1 recibe el golpe, 2 se dobla, 3 cae, 4 tendida en el suelo.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `villager_walk_down_4.png` | 4 | de frente | 3 |
| ☑ | `villager_walk_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 2 |
| ☑ | `villager_walk_right_4.png` | 4 | de perfil, hacia la derecha | 1 |
| ☑ | `villager_walk_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 2 |
| ☑ | `villager_walk_up_4.png` | 4 | de espaldas | 3 |
| ☑ | `villager_hurt_right_2.png` | 2 | de perfil, hacia la derecha | 3 |
| ☑ | `villager_dead_right_4.png` | 4 | de perfil, hacia la derecha | 1 |

### Aldeana (`villager_woman`)

- **Caminar** (`walk`, 4 fotogramas, bucle): Camina encorvada, con el vestido roto, los brazos colgando.
- **Herida** (`hurt`, 2 fotogramas): 1 retrocede por el golpe, 2 se recompone.
- **Muerte** (`dead`, 4 fotogramas): 1 recibe el golpe, 2 se dobla, 3 cae, 4 tendida en el suelo.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `villager_woman_walk_down_4.png` | 4 | de frente | 3 |
| ☑ | `villager_woman_walk_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 2 |
| ☑ | `villager_woman_walk_right_4.png` | 4 | de perfil, hacia la derecha | 1 |
| ☑ | `villager_woman_walk_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 2 |
| ☑ | `villager_woman_walk_up_4.png` | 4 | de espaldas | 3 |
| ☑ | `villager_woman_hurt_right_2.png` | 2 | de perfil, hacia la derecha | 3 |
| ☑ | `villager_woman_dead_right_4.png` | 4 | de perfil, hacia la derecha | 1 |

### Monje caído (`monk`)

- **Caminar** (`walk`, 4 fotogramas, bucle): Avanza lento y pesado con el hábito; la cabeza baja.
- **Herida** (`hurt`, 2 fotogramas): 1 retrocede por el golpe, 2 se recompone.
- **Muerte** (`dead`, 4 fotogramas): 1 recibe el golpe, 2 se dobla, 3 cae, 4 tendida en el suelo.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `monk_walk_down_4.png` | 4 | de frente | 3 |
| ☑ | `monk_walk_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 2 |
| ☑ | `monk_walk_right_4.png` | 4 | de perfil, hacia la derecha | 1 |
| ☑ | `monk_walk_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 2 |
| ☑ | `monk_walk_up_4.png` | 4 | de espaldas | 3 |
| ☑ | `monk_hurt_right_2.png` | 2 | de perfil, hacia la derecha | 3 |
| ☑ | `monk_dead_right_4.png` | 4 | de perfil, hacia la derecha | 1 |

### Rastrero (`crawler`)

- **Caminar** (`walk`, 4 fotogramas, bucle): Repta a cuatro patas, pegado al suelo, rápido.
- **Herida** (`hurt`, 2 fotogramas): 1 retrocede por el golpe, 2 se recompone.
- **Muerte** (`dead`, 4 fotogramas): 1 recibe el golpe, 2 se dobla, 3 cae, 4 tendida en el suelo.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `crawler_walk_down_4.png` | 4 | de frente | 3 |
| ☑ | `crawler_walk_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 2 |
| ☑ | `crawler_walk_right_4.png` | 4 | de perfil, hacia la derecha | 1 |
| ☑ | `crawler_walk_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 2 |
| ☑ | `crawler_walk_up_4.png` | 4 | de espaldas | 3 |
| ☑ | `crawler_hurt_right_2.png` | 2 | de perfil, hacia la derecha | 3 |
| ☑ | `crawler_dead_right_4.png` | 4 | de perfil, hacia la derecha | 1 |

### Acechador (`stalker`)

- **Caminar** (`walk`, 4 fotogramas, bucle): Avanza agachado, sigiloso, con pasos largos.
- **Herida** (`hurt`, 2 fotogramas): 1 retrocede por el golpe, 2 se recompone.
- **Muerte** (`dead`, 4 fotogramas): 1 recibe el golpe, 2 se dobla, 3 cae, 4 tendida en el suelo.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `stalker_walk_down_4.png` | 4 | de frente | 3 |
| ☑ | `stalker_walk_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 2 |
| ☑ | `stalker_walk_right_4.png` | 4 | de perfil, hacia la derecha | 1 |
| ☑ | `stalker_walk_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 2 |
| ☑ | `stalker_walk_up_4.png` | 4 | de espaldas | 3 |
| ☑ | `stalker_hurt_right_2.png` | 2 | de perfil, hacia la derecha | 3 |
| ☑ | `stalker_dead_right_4.png` | 4 | de perfil, hacia la derecha | 1 |

### Desollado (`flayed`)

- **Caminar** (`walk`, 4 fotogramas, bucle): Lento y enorme; cada paso hace que se balancee.
- **Herida** (`hurt`, 2 fotogramas): 1 retrocede por el golpe, 2 se recompone.
- **Muerte** (`dead`, 4 fotogramas): 1 recibe el golpe, 2 se dobla, 3 cae, 4 tendida en el suelo.
- **Preparar el golpe** (`windup`, 4 fotogramas): levanta los dos brazos sobre la cabeza, cada vez más alto; el último es el momento justo antes de golpear el suelo. Es el aviso para que el jugador esquive: tiene que leerse bien.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `flayed_walk_down_4.png` | 4 | de frente | 3 |
| ☑ | `flayed_walk_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 2 |
| ☑ | `flayed_walk_right_4.png` | 4 | de perfil, hacia la derecha | 1 |
| ☑ | `flayed_walk_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 2 |
| ☑ | `flayed_walk_up_4.png` | 4 | de espaldas | 3 |
| ☑ | `flayed_hurt_right_2.png` | 2 | de perfil, hacia la derecha | 3 |
| ☑ | `flayed_dead_right_4.png` | 4 | de perfil, hacia la derecha | 1 |
| ☑ | `flayed_windup_down_4.png` | 4 | de frente | 2 |
| ☑ | `flayed_windup_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 2 |
| ☑ | `flayed_windup_right_4.png` | 4 | de perfil, hacia la derecha | 2 |
| ☑ | `flayed_windup_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 2 |
| ☑ | `flayed_windup_up_4.png` | 4 | de espaldas | 2 |

### Murciélago (`bat`)

Vuela: en lugar de caminar, bate las alas (`idle`, 4 fotogramas, bucle). Al morir cae al suelo.

- **Herida** (`hurt`, 2 fotogramas): 1 retrocede por el golpe, 2 se recompone.
- **Muerte** (`dead`, 4 fotogramas): 1 recibe el golpe, 2 se dobla, 3 cae, 4 tendida en el suelo.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `bat_idle_down_4.png` | 4 | de frente | 3 |
| ☑ | `bat_idle_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 3 |
| ☑ | `bat_idle_right_4.png` | 4 | de perfil, hacia la derecha | 1 |
| ☑ | `bat_idle_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 3 |
| ☑ | `bat_idle_up_4.png` | 4 | de espaldas | 3 |
| ☑ | `bat_hurt_right_2.png` | 2 | de perfil, hacia la derecha | 3 |
| ☑ | `bat_dead_right_4.png` | 4 | de perfil, hacia la derecha | 1 |

### Barón (`baron`)

- **Caminar** (`walk`, 4 fotogramas, bucle): Camina erguido y elegante, con la capa ondeando.
- **Herida** (`hurt`, 2 fotogramas): 1 retrocede por el golpe, 2 se recompone.
- **Muerte** (`dead`, 4 fotogramas): 1 recibe el golpe, 2 se dobla, 3 cae, 4 tendida en el suelo.
- **Preparar la carga** (`windup`, 4 fotogramas): se agacha y echa el cuerpo atrás, como un velocista. Es el aviso para esquivar.
- **Embestida** (`dash`, 3 fotogramas): se lanza en horizontal, con la capa estirada hacia atrás.

| ☐ | Archivo | Fotogramas | Dirección | Prioridad |
| --- | --- | --- | --- | --- |
| ☑ | `baron_walk_down_4.png` | 4 | de frente | 3 |
| ☑ | `baron_walk_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 2 |
| ☑ | `baron_walk_right_4.png` | 4 | de perfil, hacia la derecha | 1 |
| ☑ | `baron_walk_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 2 |
| ☑ | `baron_walk_up_4.png` | 4 | de espaldas | 3 |
| ☑ | `baron_hurt_right_2.png` | 2 | de perfil, hacia la derecha | 3 |
| ☑ | `baron_dead_right_4.png` | 4 | de perfil, hacia la derecha | 1 |
| ☑ | `baron_windup_down_4.png` | 4 | de frente | 2 |
| ☑ | `baron_windup_downright_4.png` | 4 | 3/4 de frente, hacia la derecha | 2 |
| ☑ | `baron_windup_right_4.png` | 4 | de perfil, hacia la derecha | 2 |
| ☑ | `baron_windup_upright_4.png` | 4 | 3/4 de espaldas, hacia la derecha | 2 |
| ☑ | `baron_windup_up_4.png` | 4 | de espaldas | 2 |
| ☑ | `baron_dash_down_3.png` | 3 | de frente | 2 |
| ☑ | `baron_dash_downright_3.png` | 3 | 3/4 de frente, hacia la derecha | 2 |
| ☑ | `baron_dash_right_3.png` | 3 | de perfil, hacia la derecha | 2 |
| ☑ | `baron_dash_upright_3.png` | 3 | 3/4 de espaldas, hacia la derecha | 2 |
| ☑ | `baron_dash_up_3.png` | 3 | de espaldas | 2 |

## Recuento

| Prioridad | Archivos |
| --- | --- |
| 1, imprescindible | 37 |
| 2, recomendado | 39 |
| 3, completo | 36 |
| **Total** | **112** |

## Antes de publicarlas

Lo que se guarda en `games/` se publica con la licencia CC0 (ver `REUSE.toml`). Estas tiras,
como las láminas, están hechas con un generador de imágenes: decide si las publicas así antes de
hacer el commit.
