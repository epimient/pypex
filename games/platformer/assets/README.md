# Imágenes de Brinco

Originales del proyecto, dibujadas con primitivas de Pygame por
`generate_assets.py`; no incluyen arte de terceros. Desde la raíz del
repositorio:

```bash
python games/platformer/assets/generate_assets.py
```

## Mosaicos (32×32)

| Archivo | Uso |
| --- | --- |
| `grass.png` | `#` sin nada sólido encima. |
| `dirt.png` | `#` con otro sólido encima (el juego lo marca como `d`). |
| `stone.png` | `B`, bloque de piedra. |
| `spikes.png` | `^`, pinchos. |

## Hojas de animación

Los fotogramas van en fila, de izquierda a derecha. Todos miran a la derecha;
el juego los voltea con `flip_x` para mirar a la izquierda.

| Archivo | Tamaño | Fotogramas |
| --- | --- | --- |
| `hero.png` | 144×32 | 6 de 24×32: 0 quieto, 1–4 correr, 5 saltar/caer. |
| `enemy.png` | 64×32 | 2 de 32×32: caminar. |
| `coin.png` | 64×16 | 4 de 16×16: girar. |
| `flag.png` | 64×64 | 2 de 32×64: el banderín ondea. |

El aspecto se eligió para no parecerse a juegos de plataformas conocidos
(sección 8 del diseño).
