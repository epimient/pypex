# Contribuir a PyPex

## Estado y flujo

PyPex tiene un prototipo 0.0 instalable: API al estilo de LÖVE (`px.run` con `load`, `update` y `draw`; D-022), teclado, dibujo de formas, sprites, fuentes, texto, colisión rectangular y acceso avanzado explícito a Pygame. El juego de referencia 0.1 ya se ejecuta sin pantalla real; la revisión visual sigue pendiente. Todavía no hay editor, integración continua ni distribución pública. Los comandos siguientes están verificados en Linux; Windows sigue pendiente. No presentes una comprobación de una sola plataforma como validación de ambas.

## Entorno de desarrollo

```bash
# Desde la raíz del repositorio
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"

# Pruebas del motor (sin ventana real)
python -m pytest

# Ejemplo mínimo con ventana
python examples/minimal/main.py

# Juego de referencia con ventana
python games/invaders/main.py

# Sin pantalla: las pruebas ejecutan el ejemplo y el juego con eventos simulados
python -m pytest tests/test_example.py tests/test_invaders.py

# Desde 0.4: revisar y ejecutar con el comando pypex (también python -m pypex)
pypex doctor games/defense
pypex run games/defense --headless --frames 120 --screenshot /tmp/fortin.png
pypex run games/defense --stats            # con ventana: FPS y milisegundos

# Regenerar el sprite del ejemplo (solo si cambia el dibujo)
python examples/minimal/assets/generate_player.py

# Regenerar los seis gráficos originales del juego de referencia
python -m games.invaders.assets.generate_assets
```

Dependencia fijada: `pygame-ce>=2.5.8,<2.6` con Python `>=3.10` (D-010). La única combinación probada es Python 3.12.3 en Linux; ver `docs/compatibilidad.md`.

## Antes de empezar

Lee `README.md`, la tarea correspondiente en `docs/plan-0.0-0.1.md`, el contrato en `docs/contratos-api-0.1.md` y las decisiones de `docs/decisiones/README.md`. Revisa `docs/bitacora.md` antes de empezar para no repetir trabajo ni contradecir una corrección reciente. Abre una tarea acotada con resultado observable. Si cambia una API pública, describe antes su efecto en el juego de referencia y en la documentación.

Toda documentación nueva o actualizada se redacta en español. Mantén literales los identificadores, las firmas, las rutas y los comandos ejecutables; explica en español su propósito y comportamiento. La bitácora conserva intactas sus entradas anteriores.

## Criterios para aceptar un cambio

- Resuelve un criterio de aceptación concreto del plan.
- Mantiene los límites de `docs/arquitectura.md` y no obliga a usar el editor.
- Incluye una prueba que comprueba comportamiento relevante cuando la capacidad puede probarse automáticamente. Las pruebas de pantalla, entrada física y audio tienen un procedimiento manual documentado.
- Actualiza la referencia y los ejemplos afectados; los nombres, unidades y errores coinciden con la implementación.
- Registra sistemas operativos, versión de Python y dependencia Pygame realmente probados.
- Si una decisión anterior cambia, añade o actualiza un registro de decisión antes de considerarla cerrada.
- Cierra la tarea con una entrada revisable en `docs/bitacora.md`; sin ella, la tarea sigue abierta.

## Estilo de implementación

Sigue la filosofía de LÖVE (D-022): el juego escribe funciones y el motor no impone clases. Prefiere funciones pequeñas, tipos explícitos en la API pública, mensajes de error accionables y responsabilidades claras. El núcleo administra recursos de Pygame y los libera incluso cuando falla un método de ciclo de vida del juego. No ocultes excepciones del juego. Evita dependencias opcionales en el núcleo. Mantén los ejemplos de enseñanza cortos y ejecutables.

## Licencia y recursos de ejemplo

Las licencias están fijadas en D-040 y explicadas en `docs/licencia.md`: el motor y las pruebas son MPL-2.0; la plantilla, los ejemplos, los juegos y los tutoriales, 0BSD; la documentación, CC BY 4.0; las imágenes y sonidos de ejemplo, CC0 1.0. Cada contribución se entrega con la licencia de la carpeta que modifica (`REUSE.toml`). Además, cada commit lleva la línea `Signed-off-by: Nombre <correo>` (`git commit -s`), con la que quien contribuye certifica el [Developer Certificate of Origin 1.1](https://developercertificate.org/): que el código es suyo o tiene derecho a aportarlo con esa licencia (D-043). Un pull request con commits sin esa línea no se acepta hasta corregirlo (`git commit --amend -s` o `git rebase --signoff`). Los `.py` nuevos de `src/pypex` y `tests` llevan la cabecera SPDX de los demás. Los sprites, fuentes y sonidos deben ser propios o contar con permisos de distribución documentados. Para comprobarlo: `reuse lint` (herramienta REUSE, no incluida en las dependencias).
