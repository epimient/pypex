<p align="center"><img src="assets/PYPEX_logo.svg" width="560" alt="PYPEX"></p>
<p align="center">Python 2D Game Engine</p>

# PyPex

**Motor 2D en Python, sencillo.** Escribes `load`, `update(dt)` y `draw`, y PyPex se encarga de la ventana, el bucle, el teclado, el ratón, las imágenes y el sonido. Funciona sobre [pygame-ce](https://pypi.org/project/pygame-ce/).

**Web y documentación:** <https://epimient.github.io/pypex/> · **Instalar:** `pip install pypex-engine`

## Estado

Versión **0.14.0**, beta, [publicada en PyPI](https://pypi.org/project/pypex-engine/0.14.0/) y [GitHub](https://github.com/epimient/pypex/releases/tag/v0.14.0). Camino a la 1.0 ([plan](docs/plan-1.0.md)): API revisada y con política de versiones, pruebas automáticas en Linux y Windows con Python 3.10 a 3.14, `pypex export` para repartir juegos que se abren sin Python, guardado de partidas, mandos y web pública. Faltan las pruebas con personas ajenas al proyecto y jugar un juego exportado en un Windows real. macOS no está incluido.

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
```

Hay nueve juegos completos de ejemplo, cada uno con su tutorial: [Invasores](games/invaders/README.md), [Brinco](games/platformer/README.md) (plataformas), [Fortín](games/defense/README.md) (defensa de torres), [Derribo](games/demolition/README.md) (física con pymunk) y [Noche de titanes](games/robots/README.md) (lucha en plataformas con cuatro robots y sus poderes, tres arenas y objetos, contra la máquina o entre dos, con teclado o mando) y, desde 0.10, [The Blood Hunt](games/blood/README.md) (supervivencia contra hordas infinitas con rachas, Luna de Sangre, mejoras y un salón de puntuaciones). Y, desde 0.11, [Luciérnaga](games/pinball/README.md) (un pinball hecho con `px.physics`). Desde 0.12, [Polvareda](games/motocross/README.md) (carreras de motos con muelles y motores). Y desde 0.15, [Guardianes del Reino Antiguo](games/guardianes/README.md) (combate por turnos escrito con clases, para aprender programación orientada a objetos).

## Probarlo desde el repositorio

Para hacer juegos basta con `pip install pypex-engine` y el [inicio rápido](docs/inicio-rapido.md). Para trabajar en PyPex, desde la raíz del repositorio:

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
6. [Física](docs/fisica.md): objetos que caen, ruedan y rebotan, cuerdas y bisagras con `px.physics` (desde 0.11, `pip install "pypex-engine[physics]"`), también al exportar.
7. [Tutorial de Derribo](docs/tutorial/derribo.md): desde 0.8, un juego con física en 6 pasos (honda, torres de cajas, choques con pymunk).
8. [Tutorial de Noche de titanes](docs/tutorial/titanes.md): desde 0.9, un juego de lucha en 8 pasos (golpes y porcentaje, vidas, la máquina, poderes, sensación de golpe).
9. [Tutorial de The Blood Hunt](docs/tutorial/blood.md): desde 0.10, un juego de hordas en 8 pasos (cámara, horda sin fin, espada y ballesta, rachas, mejoras, la noche con canvas y luces).
10. [Tutorial de Luciérnaga](docs/tutorial/luciernaga.md): desde 0.11, un pinball con `px.physics` en 6 pasos (mesa, palas, rebotes, bisagras, luces).
11. [Tutorial de Polvareda](docs/tutorial/polvareda.md): desde 0.12, carreras de motos en 6 pasos (pista por piezas, muelles y motor, salto, rivales).
12. [Tutorial de Guardianes](docs/tutorial/guardianes.md): desde 0.15, programación orientada a objetos con un combate por turnos en 6 pasos (clases, propiedades, herencia y polimorfismo, composición, clase abstracta, una persona o la máquina).
13. [Publica tu juego](docs/publica-tu-juego.md): desde 0.6, del juego terminado a una página de itch.io que se descarga sin Python, cumpliendo las licencias.
14. [Pasar de 0.5 a 1.0](docs/cambios-1.0.md): qué revisar en un juego de 0.5 y qué hay de nuevo.
15. [Prueba PyPex](docs/prueba-externa.md): instrucciones para quien prueba PyPex desde cero y cómo enviar el informe.
16. [Referencia de la API](docs/referencia-api.md): cada función de `px.run`, `px.graphics`, `px.keyboard`, `px.input`, `px.mouse`, `px.audio`, `px.tilemap`, `px.scene`, `px.window`, `px.timer` y `px.Rect`, y el comando `pypex`, con ejemplos.
17. [Documento maestro](PLAN_MAESTRO_PYPEX.md): visión, decisiones y hoja de ruta.
18. [Arquitectura](docs/arquitectura.md): límites y dependencias de los sistemas.
19. [Contrato de la API](docs/contrato-api.md): comportamiento exacto de 0.1 a 0.14 (también del comando `pypex` y de las escenas), con la versión de cada función.
20. [Plan de trabajo 0.0 y 0.1](docs/plan-0.0-0.1.md): tareas, dependencias y criterios de aceptación.
21. [Plan de trabajo 0.2](docs/plan-0.2.md): audio, mosaicos, cámara, animaciones, colisiones y segundo juego.
22. [Plan de trabajo 0.3](docs/plan-0.3.md): ratón, caminos, partículas e interfaz (cerrado en Linux).
23. [Plan de trabajo 0.4](docs/plan-0.4.md): comando `pypex`, plantilla, diagnóstico, perfilado y recarga (cerrado en Linux).
24. [Diseño de las herramientas de 0.4](docs/diseno-herramientas.md): el recorrido de una persona haciendo su primer juego.
25. [Plan de trabajo 0.5](docs/plan-0.5.md) y [diseño de las escenas](docs/diseno-escenas.md): estructura desde el código (escenas, varios archivos).
26. [Plan de trabajo 1.0](docs/plan-1.0.md) y [registro de cambios](CHANGELOG.md): versión estable, empaquetado de juegos y política de versiones.
27. [Diseño de Invasores de PyPex](docs/diseno-space-invaders.md): reglas y recursos del juego de referencia 0.1.
28. [Diseño de Brinco](docs/diseno-plataformas.md): el juego de plataformas que guía la versión 0.2.
29. [Diseño de Fortín](docs/diseno-defensa.md): el juego de defensa de torres de 0.3.
30. [Jugar a Fortín](games/defense/README.md): controles, reglas y estructura del juego de defensa de torres de 0.3.
31. [Ejecutar Invasores de PyPex](games/invaders/README.md): controles y estructura del ejemplo completo.
32. [Jugar a Brinco](games/platformer/README.md): controles, reglas y estructura del juego de plataformas de 0.2.
33. [Jugar a Derribo](games/demolition/README.md): controles, reglas y niveles del juego de física de 0.8.
34. [Noche de titanes](games/robots/README.md): controles, titanes y poderes, arenas, objetos, marcador y reglas del juego de lucha de 0.9, contra la máquina o entre dos.
35. [The Blood Hunt](games/blood/README.md): desde 0.10, controles (teclado y ratón o mando, pantalla completa con `F11`), reglas, criaturas, animaciones y estructura del juego de hordas.
36. [Luciérnaga](games/pinball/README.md): desde 0.11, controles, reglas y estructura del pinball hecho con `px.physics`.
37. [Polvareda](games/motocross/README.md): desde 0.12, controles, reglas y estructura de las carreras de motos.
38. [Guardianes del Reino Antiguo](games/guardianes/README.md): desde 0.15, controles, guardianes, reglas y archivos del combate por turnos escrito con clases.
39. [Decisiones de arquitectura](docs/decisiones/README.md): acuerdos y asuntos pendientes.
40. [Compatibilidad verificada](docs/compatibilidad.md): sistemas, versiones y pruebas reales.
41. [Bitácora de trabajo](docs/bitacora.md): qué hizo cada agente, con evidencia y pendientes.
42. [Licencia](docs/licencia.md): qué licencia tiene cada parte y qué puedes hacer con tu juego.
43. [PyPex frente a LÖVE](docs/comparacion-love.md): qué módulos faltan respecto a un motor consolidado y qué prioridad tienen.
44. [Guía de contribución](CONTRIBUTING.md) y [guía para agentes](AGENTS.md).
45. [PyPex y la IA](docs/ia.md): el servidor MCP `pypex mcp` (desde 0.14), las [skills](skills/) y la documentación para modelos.

El [borrador inicial](pypex.md) conserva la idea original. Ante una diferencia, rige la decisión aceptada más reciente en `docs/decisiones/` y luego el documento maestro. El contrato se comprueba con pruebas automáticas en Linux y Windows.

## Inspiración

La forma de escribir un juego en PyPex (funciones `load`, `update(dt)` y `draw` que el motor llama) se inspira en [LÖVE](https://love2d.org), el motor 2D de Lua, al que agradecemos su sencillez. PyPex es un proyecto independiente: no contiene código de LÖVE y su API está pensada para Python y en español.

## Principios

Python como base · Desarrollo desde código · Preparado para agentes de IA · Adecuado para enseñar · Código abierto.

El motor es **MPL-2.0** ([`LICENSE`](LICENSE)): quien distribuya archivos de PyPex, modificados o no, debe ofrecer su código. **Tu juego puede tener la licencia que quieras**, también privativa, y venderse. La plantilla de `pypex new`, los ejemplos y los tutoriales son **0BSD**: cópialos sin obligaciones. La documentación es CC BY 4.0. Detalles en [`docs/licencia.md`](docs/licencia.md) y avisos de terceros en [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). En PyPI se publica como [`pypex-engine`](https://pypi.org/project/pypex-engine/) (el nombre `pypex` es de otro proyecto).
