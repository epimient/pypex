# PyPex

**Construye mundos con Python.** PyPex es un motor 2D en planificación, pensado para crear juegos completos en Python sobre Pygame. Su desarrollo comienza por un núcleo que funciona sin editor visual.

## Estado

El repositorio contiene el **prototipo 0.0** del motor, con una API de funciones (D-022): el juego escribe `load()`, `update(dt)` y `draw()` y llama a `px.run()`. Incluye teclado, dibujo de formas, sprites, fuentes, texto, colisión rectangular, sonido (`px.audio`, primera pieza de 0.2) y acceso avanzado explícito a Pygame.

```python
import pypex as px

x = 100

def update(dt):
    global x
    if px.keyboard.is_down("right"):
        x += 200 * dt

def draw():
    px.graphics.rectangle("fill", x, 100, 40, 40)

px.run("Hola, PyPex", 640, 480)
``` El [juego de referencia 0.1](games/invaders/README.md) ya implementa el [diseño sencillo aprobado](docs/diseno-space-invaders.md) en Linux; audio y editor siguen fuera de esta versión. La evidencia de plataformas está en [compatibilidad](docs/compatibilidad.md); la prueba visual y Windows siguen pendientes.

## Probarlo

Desde la raíz del repositorio:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"
python games/invaders/main.py      # juego de referencia
python examples/minimal/main.py    # ejemplo mínimo
pypex doctor                       # desde 0.4: revisa la instalación
pypex new mi_juego                 # crea un juego mínimo que funciona
pypex run mi_juego                 # lo ejecuta (también: python mi_juego/main.py)
```

En cada terminal nueva vuelve a ejecutar `source .venv/bin/activate`. Un
`ModuleNotFoundError: No module named 'pypex'` (o `'pygame'`) significa que se
está usando el Python del sistema y no el del entorno.

## Empieza aquí

Toda la documentación se lee también en la web: **<https://epimient.github.io/pypex/>**.

1. [Inicio rápido](docs/inicio-rapido.md): instala, crea y ejecuta tu primer juego con el comando `pypex`, y qué hacer cuando algo falla.
2. [Tutorial paso a paso](docs/tutorial/README.md): construye Invasores de PyPex desde cero, en pasos ejecutables.
3. [Tutorial de Brinco](docs/tutorial/brinco.md): el juego de plataformas de 0.2 en 8 pasos (mapas, cámara, animaciones, choques).
4. [Tutorial de Fortín](docs/tutorial/fortin.md): el juego de defensa de torres de 0.3 en 7 pasos (ratón, caminos, partículas, botones).
5. [Organizar un juego en escenas](docs/tutorial/escenas.md): desde 0.5, un archivo por pantalla con `px.scene`.
6. [Publica tu juego](docs/publica-tu-juego.md): desde 0.6, del juego terminado a una página de itch.io que se descarga sin Python, cumpliendo las licencias.
7. [Referencia de la API](docs/referencia-api.md): cada función de `px.run`, `px.graphics`, `px.keyboard`, `px.mouse`, `px.audio`, `px.tilemap`, `px.scene`, `px.window`, `px.timer` y `px.Rect`, y el comando `pypex`, con ejemplos.
8. [Documento maestro](PLAN_MAESTRO_PYPEX.md): visión, decisiones y hoja de ruta.
9. [Arquitectura](docs/arquitectura.md): límites y dependencias de los sistemas.
10. [Contrato de la API](docs/contrato-api.md): comportamiento exacto de 0.1 a 0.6 (también del comando `pypex` y de las escenas), con la versión de cada función.
11. [Plan de trabajo 0.0 y 0.1](docs/plan-0.0-0.1.md): tareas, dependencias y criterios de aceptación.
12. [Plan de trabajo 0.2](docs/plan-0.2.md): audio, mosaicos, cámara, animaciones, colisiones y segundo juego.
13. [Plan de trabajo 0.3](docs/plan-0.3.md): ratón, caminos, partículas e interfaz (cerrado en Linux).
14. [Plan de trabajo 0.4](docs/plan-0.4.md): comando `pypex`, plantilla, diagnóstico, perfilado y recarga (cerrado en Linux).
15. [Diseño de las herramientas de 0.4](docs/diseno-herramientas.md): el recorrido de una persona haciendo su primer juego.
16. [Plan de trabajo 0.5](docs/plan-0.5.md) y [diseño de las escenas](docs/diseno-escenas.md): estructura desde el código (escenas, varios archivos).
17. [Plan de trabajo 1.0](docs/plan-1.0.md) y [registro de cambios](CHANGELOG.md): versión estable, empaquetado de juegos y política de versiones.
18. [Diseño de Invasores de PyPex](docs/diseno-space-invaders.md): reglas y recursos del juego de referencia 0.1.
19. [Diseño de Brinco](docs/diseno-plataformas.md): el juego de plataformas que guía la versión 0.2.
20. [Diseño de Fortín](docs/diseno-defensa.md): el juego de defensa de torres de 0.3.
21. [Jugar a Fortín](games/defense/README.md): controles, reglas y estructura del juego de defensa de torres de 0.3.
22. [Ejecutar Invasores de PyPex](games/invaders/README.md): controles y estructura del ejemplo completo.
23. [Jugar a Brinco](games/platformer/README.md): controles, reglas y estructura del juego de plataformas de 0.2.
24. [Decisiones de arquitectura](docs/decisiones/README.md): acuerdos y asuntos pendientes.
25. [Compatibilidad verificada](docs/compatibilidad.md): sistemas, versiones y pruebas reales.
26. [Bitácora de trabajo](docs/bitacora.md): qué hizo cada agente, con evidencia y pendientes.
27. [Licencia](docs/licencia.md): qué licencia tiene cada parte y qué puedes hacer con tu juego.
28. [Guía de contribución](CONTRIBUTING.md) y [guía para agentes](AGENTS.md).

El [borrador inicial](pypex.md) conserva la idea original. Ante una diferencia, rige la decisión aceptada más reciente en `docs/decisiones/` y luego el documento maestro. El contrato de 0.1 está validado por el prototipo 0.0 en Linux; Windows sigue pendiente.

## Inspiración

La forma de escribir un juego en PyPex (funciones `load`, `update(dt)` y `draw` que el motor llama) se inspira en [LÖVE](https://love2d.org), el motor 2D de Lua, al que agradecemos su sencillez. PyPex es un proyecto independiente: no contiene código de LÖVE y su API está pensada para Python y en español.

## Principios

Python como base · Desarrollo desde código · Preparado para agentes de IA · Adecuado para enseñar · Código abierto.

El motor es **MPL-2.0** ([`LICENSE`](LICENSE)): quien distribuya archivos de PyPex, modificados o no, debe ofrecer su código. **Tu juego puede tener la licencia que quieras**, también privativa, y venderse. La plantilla de `pypex new`, los ejemplos y los tutoriales son **0BSD**: cópialos sin obligaciones. La documentación es CC BY 4.0. Detalles en [`docs/licencia.md`](docs/licencia.md) y avisos de terceros en [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). En PyPI se publica como [`pypex-engine`](https://pypi.org/project/pypex-engine/) (el nombre `pypex` es de otro proyecto).
