# Imágenes de Noche de titanes

Todas son originales del proyecto, dibujadas con primitivas de Pygame por
`generate_assets.py`; no incluyen arte de terceros. Desde la raíz del
repositorio:

```bash
python -m games.robots.assets.generate_assets
```

| Archivo | Qué es |
| --- | --- |
| `robot_tuerca.png`, `robot_voltio.png`, `robot_yunque.png`, `robot_helice.png` | Tira de cinco fotogramas de 32×32 (160×32): quieto, golpe normal, golpe fuerte, poder y golpeado. |
| `sword.png`, `laser.png`, `bomb.png` | Objetos de 24×8, 14×9 y 12×12. |

## Sistema visual

Para que los cuatro robots parezcan del mismo juego y se lean de noche:

- Todo mira a la derecha. El suelo es la fila 31 y el cuerpo está centrado
  en la columna 16; nada de color toca los lados, así que el contorno cabe.
- Contorno de 1 píxel casi negro (`#0E0C16`) alrededor de todo.
- Tres tonos por pintura (luz, base y sombra) con la luz arriba a la derecha,
  como la luna del escenario; tres grises de metal comunes.
- Una silueta distinta por robot (orugas, piernas finas, pies enormes,
  hélice), para reconocerlos aunque no se vea el color.
- Entre 9 y 12 colores por tira.
