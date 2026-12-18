# Imágenes de The Blood Hunt

Las figuras, el retrato, los iconos y la portada se recortan de las láminas de
concepto de [`docs/blood`](../../../docs/blood/) (`bestiario.png`, `assets_powers.png`, `juego.png` e
`inicio.png`), que no viajan con el juego al exportarlo. El autor del proyecto
las creó con un generador de imágenes (ChatGPT) y las publica, como todas las
imágenes del juego, bajo CC0 (D-071). La luz se genera por programa. Para rehacerlas, desde la raíz del
repositorio:

```bash
python games/blood/assets/make_sprites.py
```

El programa recorta cada figura, la reduce y le quita el semitransparente
(alfa por debajo de 128 a 0, el resto opaco) para que no queden halos del
fondo. Después añade un borde oscuro de 1 px y guarda también una versión
blanca (`*_flash.png`) para el destello de golpe.

| Archivo | Tamaño | Qué es |
| --- | --- | --- |
| `hunter_sword.png`, `hunter_crossbow.png` | 38×32, 35×33 (más el borde) | El cazador con cada arma. |
| `villager.png`, `villager_woman.png`, `monk.png`, `crawler.png`, `stalker.png`, `flayed.png`, `bat.png`, `baron.png` | 22–32 px de alto | Las criaturas. |
| `slash.png`, `bolt.png` | 23×36, 26×7 | Corte y virote, opacos sobre negro: se dibujan en modo `"add"`. |
| `light.png` | 128×128 | Degradado radial para la luz. |
| `portrait.png`, `icon_*.png` | 45×45, 26×26, 14×14 | Retrato e iconos del marcador. |
| `title.png` | 640×360 | Fondo de la portada, sin el menú de la lámina. |

## Animaciones

`make_animations.py` convierte tiras de fotogramas, dibujadas a mano o
generadas, en animaciones del juego. La lista completa de los 112 archivos
(cazador en ocho direcciones y todas las criaturas), con qué debe mostrar cada
uno, sus prioridades y el texto para el generador, está en
[`ANIMACIONES.md`](ANIMACIONES.md).

Cada tira es una fila de celdas iguales y va en `assets/anim_src` con el nombre
`<figura>_<acción>_<dirección>_<fotogramas>.png`, por ejemplo
`hunter_walk_up_6.png`. El fondo puede ser transparente o magenta plano
(`#FF00FF`).

```bash
python games/blood/assets/make_animations.py
```

El programa limpia cada fotograma igual que las figuras y lo reduce a la altura
de la figura del juego, con la misma escala en toda la tira. Alinea los pies y
guarda el resultado en `assets/anim` con su versión blanca. Si falta una
dirección, el juego usa la más parecida y, si no hay ninguna, la animación por
partes.

Las 112 tiras de la lista existen ya. Las fuentes de `anim_src` las generó el
autor con el mismo generador de imágenes y ocupan unos 100 MB, así que no están
en el repositorio (`.gitignore`); el juego solo lee las convertidas de `anim`
(1,3 MB). Los recortes de `anim_refs` son las figuras que se dieron al
generador como referencia. Si exportas el juego en tu equipo con `anim_src`
dentro, `pypex export` la incluye: muévela fuera antes de exportar.
