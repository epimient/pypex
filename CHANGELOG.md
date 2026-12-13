# Registro de cambios

Todos los cambios visibles de PyPex, de la versión más reciente a la más
antigua. Sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.1.0/) y
la política de versiones del [contrato de la API](docs/contrato-api.md#política-de-versiones-desde-050-d-045).
El paquete se publica en PyPI como `pypex-engine`.

## [Sin publicar]

### Añadido
- Plan de trabajo de la 1.0 (`docs/plan-1.0.md`) y política de versiones.

## [0.5.0] - 2026-12-13

Primera versión publicada. Reúne todo lo construido de 0.1 a 0.5.

### Añadido
- **Núcleo (0.1):** `px.run` con `load`, `update(dt)` y `draw`; teclado
  (`px.keyboard.is_down`, `keypressed`, `keyreleased`); imágenes, formas,
  texto y colores (`px.graphics`); choques rectangulares (`px.Rect`).
- **Mecánicas (0.2):** sonido y música (`px.audio`); mapas de mosaicos con
  choques (`px.tilemap`); cámara (`translate`, `push`, `pop`); animaciones
  por fotogramas (`new_quad`).
- **Sistemas (0.3):** ratón (`px.mouse`, `mousepressed`, `mousereleased`);
  círculos y líneas; búsqueda de caminos en mapas (`find_path`); partículas;
  `printf` con ajuste de línea.
- **Herramientas (0.4):** comando `pypex` (`new`, `run`, `doctor`,
  `version`); `pypex run` con `--watch`, `--stats`, `--profile`,
  `--headless`, `--frames`, `--screenshot` y `--seed`; errores en español que
  señalan la línea del juego y sugieren nombres parecidos.
- **Estructura (0.5):** escenas opcionales (`px.scene.switch`, `push`, `pop`,
  `current`) con `enter`, `leave`, `pause` y `resume`.
- Fuente por defecto incluida: Noto Sans Bold (OFL-1.1).
- Pruebas automáticas en Linux y Windows con Python 3.10 a 3.14.

### Corregido antes de publicar
- En Windows, los mensajes de recurso no encontrado mostraban las rutas con
  las barras invertidas duplicadas (`C:\\Users\\…`); ahora salen tal cual.
  La sugerencia «¿Quisiste decir…?» usa siempre `/`, que también vale en
  Windows.

### Licencia
- Motor MPL-2.0; plantilla de `pypex new` 0BSD. Los juegos eligen su
  licencia.

[Sin publicar]: #
[0.5.0]: https://pypi.org/project/pypex-engine/0.5.0/
