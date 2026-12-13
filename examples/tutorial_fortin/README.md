# Programas del tutorial de Fortín

Cada `pasoN_*.py` es un programa completo que corresponde a un paso de
[`docs/tutorial/fortin.md`](../../docs/tutorial/fortin.md). Se ejecutan desde
la raíz del repositorio, por ejemplo:

```bash
python examples/tutorial_fortin/paso3_enemigos.py
```

| Paso | Archivo | Qué añade |
| --- | --- | --- |
| 1 | `paso1_mapa.py` | El mapa y el camino más corto hasta el castillo. |
| 2 | `paso2_torres.py` | Colocar y vender torres con el ratón, sin cerrar el camino. |
| 3 | `paso3_enemigos.py` | Enemigos que siguen el camino y lo recalculan. |
| 4 | `paso4_disparos.py` | Las torres disparan; `1` y `2` eligen torre. |
| 5 | `paso5_efectos.py` | Partículas y sonido. |
| 6 | `paso6_panel.py` | Panel con botones y las cinco oleadas del mapa 1. |
| 7 | `paso7_juego.py` | El juego completo, en un solo archivo: dos mapas, pausa y resultado. |

`assets/`, `sounds/` y `maps/` son copias de los de
[`games/defense/`](../../games/defense/): imágenes y sonidos originales del
proyecto, generados por `generate_assets.py` y `generate_sounds.py` (ver los
`README.md` de esas carpetas).
