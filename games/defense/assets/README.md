# Imágenes de Fortín

Originales del proyecto, dibujadas con primitivas de Pygame por
`generate_assets.py`; no incluyen arte de terceros. Desde la raíz del
repositorio:

```bash
python games/defense/assets/generate_assets.py
```

| Archivo | Tamaño | Uso |
| --- | --- | --- |
| `grass.png` | 32×32 | `.` hierba (también debajo de las torres). |
| `rock.png` | 32×32 | `#` roca. |
| `water1.png`, `water2.png` | 32×32 | `~` agua; se alternan cada medio segundo. |
| `exit.png` | 32×32 | `S`, cueva de la que salen los enemigos. |
| `castle.png` | 32×32 | `C`, el castillo. |
| `ballesta.png`, `bombarda.png` | 32×32 | Torres; también son el icono de su botón. |
| `caracol.png`, `liebre.png`, `jabali.png` | 48×24 | 2 fotogramas de 24×24 en fila: andar. |
| `bolt.png` | 8×8 | Virote de la Ballesta. |
| `ball.png` | 10×10 | Bala de la Bombarda. |

Todo mira a la derecha; el juego lo voltea con `flip_x`. Nada gira: el diseño
evita rotar imágenes.
