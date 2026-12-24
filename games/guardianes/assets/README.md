# Imágenes de Guardianes del Reino Antiguo

Todas son originales del proyecto, dibujadas con primitivas de pygame por
`hacer_arte.py`; no incluyen arte de terceros (CC0, como todas las imágenes de
los juegos de ejemplo). Desde la raíz del repositorio:

```bash
python games/guardianes/assets/hacer_arte.py
```

| Archivo | Qué es |
| --- | --- |
| `guerrera_luz.png`, `mago_luz.png`, `arquera_luz.png` | Bando Luz: tira de cuatro fotogramas de 32×32 (128×32): quieto, ataque, golpeado y derribado. |
| `guerrera_sombra.png`, `mago_sombra.png`, `arquera_sombra.png` | Lo mismo para el bando Sombra. |

## Sistema visual

- Todo mira a la derecha (el bando de la derecha se dibuja volteado), con los
  pies en la fila 31 y el cuerpo centrado en la columna 16. En el juego se
  dibujan al doble.
- Contorno de 1 píxel casi negro y tres tonos por material, con la luz arriba.
- La piel, el metal y la madera son comunes; la tela es azul y oro en Luz y
  granate y plata en Sombra.
- Cada guardián tiene una silueta propia para reconocerlo sin color: escudo y
  penacho, sombrero alto y bastón, capucha y arco.

El fondo (cielo, sol, montañas, columnas y suelo) no es un archivo: lo dibuja
`escenas.py` una vez en un canvas al cargar.
