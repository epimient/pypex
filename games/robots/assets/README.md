# Imágenes de Batalla de robots

`robot_orange.png`, `robot_blue.png`, `sword.png`, `laser.png` y `bomb.png`
son originales del proyecto, dibujadas
con primitivas de Pygame por `generate_assets.py`; no incluyen arte de
terceros. Cada una es una tira de tres fotogramas de 32×32 mirando a la
derecha: quieto, golpe normal y golpe fuerte. Los objetos (espada de 24×8,
pistola de 14×9 y bomba de 12×12) también miran a la derecha. Desde la raíz
del repositorio:

```bash
python -m games.robots.assets.generate_assets
```
