# PyPex — Documento maestro y hoja de ruta

> **Construye mundos con Python.**
> Estado: borrador de planificación, 12 de diciembre de 2026.

## 1. Propósito

PyPex será un motor para crear videojuegos 2D en Python. Su primera forma priorizará el **desarrollo desde código**: un juego completo debe poder desarrollarse, ejecutarse, probarse y distribuirse sin abrir un editor visual. PyPex administrará el ciclo de ejecución y ofrecerá sistemas reutilizables sobre Pygame. El editor, llamado provisionalmente **PyPex Studio**, llegará después y usará el motor como un componente independiente.

La meta es reducir el trabajo repetitivo de configurar ventanas, entrada, tiempo, escenas, recursos y dibujo, sin quitar al desarrollador el control de la lógica de su juego. PyPex toma inspiración de las funciones de ciclo de vida de [LÖVE](https://love2d.org/wiki/love) y de la composición mediante [escenas](https://docs.godotengine.org/en/stable/getting_started/step_by_step/nodes_and_scenes.html) y [señales](https://docs.godotengine.org/en/stable/getting_started/step_by_step/signals.html) de Godot. Tendrá una API propia, diseñada para Python.

## 2. Principios del proyecto

| Principio | Compromiso verificable |
| --- | --- |
| **Python como base** | El motor y los juegos se programan en Python. La API pública usa nombres, tipos, excepciones y convenciones comprensibles para quien conoce Python. |
| **Desarrollo desde código** | Toda función necesaria para crear y ejecutar un juego tiene una vía desde código. Studio será opcional. |
| **Preparado para agentes de IA** | La documentación explica contratos, ejemplos, estructura y límites de cada sistema; un agente puede localizar la API correcta y verificar su trabajo sin adivinar. |
| **Adecuado para enseñar** | El primer tutorial enseña un juego pequeño con funciones `load`, `update` y `draw`, sin exigir POO, con errores claros y ejemplos ejecutables (D-022). |
| **Código abierto** | El código del motor será público, modificable y extensible bajo una licencia GPL con el permiso necesario para que cada autor elija la licencia de su juego. El texto legal exacto está pendiente. |

## 3. Decisiones acordadas

| Tema | Decisión | Consecuencia |
| --- | --- | --- |
| Modelo de programación | Funciones al estilo de LÖVE: `load`, `update(dt)`, `draw`, `keypressed` y `keyreleased`, ejecutadas por `px.run()` (D-022; sustituye a las clases de D-002). | El juego no hereda de clases del motor; el orden del fotograma está documentado en el contrato. |
| Base multimedia | Pygame debajo de PyPex. | PyPex administra ventana, eventos, reloj y presentación de cada fotograma. |
| Acceso avanzado | Acceso **explícito** a Pygame. | Habrá una vía documentada para casos avanzados; el código ordinario usa la API de PyPex. |
| Plataformas iniciales | Linux y Windows. | Cada entrega debe verificarse en ambos sistemas antes de darse por terminada. |
| Primera demostración | Un juego arcade pequeño y completo. | La API se valida con un juego real, además de pruebas aisladas. |
| Editor | Posterior e independiente del motor. | El núcleo nunca depende de Studio. |
| Juegos de terceros | Cada autor elige la licencia de su juego. | Hay que formalizar una excepción o esquema de licencia que lo permita antes de publicar el motor. |
| Escenas en 0.1 | Una escena activa y cambio explícito, sin pila de escenas. | Sustituida por D-022: como en LÖVE, el motor no tiene escenas; el juego usa una variable de estado. |
| Juego de referencia de 0.1 | Un Space Invaders sencillo. | Prueba teclado, proyectiles, colisiones básicas, puntuación y pantallas con una variable de estado. |
| Versión de GPL | GPL 3.0 solo (`GPL-3.0-only`). | El permiso adicional para juegos con licencia propia sigue pendiente de redacción y revisión. |
| Entrada en 0.1 | Teclas por nombre: `px.keyboard.is_down("left", "a")` y la función `keypressed(key)` (D-022; sustituye a las acciones de D-009). | Sin registro previo de acciones; varias teclas en una misma consulta dan controles alternativos. |

### 3.1 Límite entre PyPex y Pygame

PyPex ofrece la vía normal para el bucle, el teclado, los gráficos y los recursos. El audio se incorporará cuando una fase aprobada lo requiera. El acceso a Pygame se ofrece de forma deliberada, en un punto identificable de la API y con ejemplos de cuándo usarlo. Un juego que emplee ese acceso sigue dejando a PyPex el control del bucle, la ventana, la cola de eventos y el orden de actualización. No se promete que los detalles internos de Pygame expuestos por esa vía permanezcan estables entre versiones de PyPex; el contrato de compatibilidad se definirá antes de 0.1.

LÖVE ofrece funciones de carga, actualización y dibujo, pero deja la organización de estados o escenas al juego. PyPex adopta esa sencillez (D-022): el motor no tiene escenas ni entidades. Un menú, una partida y una pantalla final se distinguen con una variable de estado del juego, como hace Invasores de PyPex. El [contrato](docs/contrato-api.md) explica el orden del fotograma y cómo organizar un juego más grande.

**Base elegida para el prototipo:** `pygame-ce>=2.5.8,<2.6` con Python `>=3.10` (D-010). La [matriz de compatibilidad](docs/compatibilidad.md) solo confirma Python 3.12.3 en Linux; Windows y las otras versiones de Python siguen pendientes de prueba. La política de actualización se revisará con esos resultados. No se intentará mantener compatibilidad simultánea con dos distribuciones de Pygame en 0.1 sin una necesidad demostrada.

### 3.2 Licencia del motor y libertad de los juegos

La intención acordada tiene dos partes: **PyPex se publica bajo GPL 3.0 solo (`GPL-3.0-only`)** y **quien hace un juego con PyPex puede elegir la licencia de ese juego**. Una GPL sin permiso adicional puede entrar en conflicto con esa segunda parte cuando se distribuye un juego que incorpora la biblioteca del motor. La [GPLv3 permite permisos adicionales en su sección 7](https://www.gnu.org/licenses/gpl-3.0.html); existen precedentes de excepciones para bibliotecas de ejecución, como la [excepción de GCC](https://www.gnu.org/licenses/gcc-exception-3.1-faq.html).

**Decisión pendiente antes de publicar código bajo licencia:** redactar y revisar el permiso aplicable al uso del motor por juegos de terceros, definir si cubre también complementos y herramientas, y comprobar compatibilidad de las dependencias. No se afirmará que los juegos pueden usar cualquier licencia hasta que esos términos existan en el repositorio.

## 4. Experiencia objetivo

Un desarrollador instala PyPex, escribe las funciones `load`, `update(dt)` y `draw` en un archivo y llama a `px.run()`. El motor inicializa y cierra los subsistemas, procesa eventos, calcula `dt`, llama a las funciones de ciclo de vida en un orden documentado, dibuja y presenta el fotograma. Los recursos se cargan mediante rutas relativas al proyecto y los errores indican el archivo y la causa del problema.

La API conceptual del borrador original usaba `Game`, `Scene`, `Entity`, `Sprite` e `Input`. Al construir el juego arcade resultó demasiado compleja y D-022 la sustituyó por funciones al estilo de LÖVE: `px.run`, `px.graphics`, `px.keyboard` y `px.Rect`. Los nombres públicos y sus firmas se congelarán solo al cerrar 0.1.

## 5. Arquitectura inicial

```mermaid
flowchart TB
    Juego[Juego Python] --> API[API pública de PyPex Engine]
    Studio[PyPex Studio · fase posterior] --> API
    API --> Nucleo[px.run: bucle y tiempo]
    API --> Recursos[px.keyboard, px.graphics y px.Rect]
    Nucleo --> Adaptador[Adaptador: ventana, eventos y tiempo]
    Nucleo --> Recursos
    Recursos --> Pygame
    Adaptador --> Pygame[Pygame]
```

**Reglas de diseño:**

1. El motor funciona sin Studio, CLI, física avanzada ni editor de mapas.
2. Los módulos dependen de contratos públicos pequeños. Se evita que cada módulo importe a todos los demás.
3. La lógica del juego pertenece al juego; PyPex ofrece ciclo de vida y servicios reutilizables.
4. El orden del fotograma es fijo y documentado: teclado, `update(dt)`, limpieza, `draw()` y presentación. Los objetos del juego pertenecen al juego, no al motor.
5. La API avanzada de Pygame tendrá un lugar explícito y no se mezclará accidentalmente con la API de alto nivel.
6. Toda función pública llevará tipos, explicación, ejemplo mínimo y prueba de comportamiento relevante.

El modelo es de funciones, como en LÖVE; el juego puede usar sus propias clases si lo desea, pero el motor no las exige. Escenas, componentes, señales, serialización o programación de guiones adicional se incorporarán solo cuando un caso de uso lo justifique. El código Python del juego ya es el primer sistema de guiones.

En el prototipo 0.0, el adaptador posee la ventana, el reloj, la cola de eventos y la presentación del fotograma. `px.keyboard` usa constantes de Pygame y `px.graphics` usa sus primitivas de dibujo directamente; estos usos quedan acotados por el [documento de arquitectura](docs/arquitectura.md). Si falla una función del juego, el motor cierra Pygame y el error se propaga sin cambios.

## 6. Hoja de ruta por resultados

Las versiones indican capacidades y criterios de salida, **no fechas prometidas**. Una fase se cierra cuando su juego o ejemplo de referencia funciona y sus contratos están documentados.

| Versión | Resultado | Alcance principal | Criterio de salida |
| --- | --- | --- | --- |
| **0.0 — Diseño ejecutable** | API mínima validada mediante un prototipo. | Estructura del paquete, dependencia Pygame, ciclo de vida, decisiones de licencia y primer ejemplo. | Un ejemplo abre, actualiza y cierra en Linux y Windows; quedan registrados los contratos públicos propuestos. |
| **0.1 — Núcleo** | Un Space Invaders sencillo y completo hecho con PyPex y Python. | Ventana, bucle, `dt`, teclado, sprites, recursos, colisiones rectangulares básicas y texto de puntuación. | Juego ejecutable en Linux y Windows; tutorial reproducible; pruebas del bucle, teclado, colisiones y pantallas del juego. |
| **0.2 — Mecánicas de juego** | Herramientas frecuentes para juegos 2D. | Colisiones más amplias, animaciones, cámara, audio y mapas de mosaicos. | Segundo ejemplo usa estas capacidades sin rehacer el bucle ni saltar a Pygame para tareas comunes. |
| **0.3 — Sistemas avanzados** | Composición y herramientas de juego más complejas. | Componentes reutilizables si hacen falta, físicas opcionales, partículas, UI y navegación. | Cada sistema tiene un caso de uso real, límites claros y prueba de integración. |
| **0.4 — Herramientas de desarrollo** | Flujo de proyecto repetible. | CLI, plantilla de proyecto, diagnóstico, perfilado y recarga de recursos donde sea viable. | Crear, ejecutar y diagnosticar un proyecto sigue una guía y comandos estables. |
| **0.5 — Estructura** (D-038) | Juegos de varias pantallas y varios archivos, desde el código. | Escenas opcionales sin clases (`px.scene`, D-039), datos compartidos en módulos del juego, guía y Fortín reorganizado. | Un juego con varias pantallas se reparte en archivos con las funciones de siempre, sin que ninguna pregunte en qué pantalla está, y un juego de un solo archivo sigue igual. |
| **Studio** (sin fecha, D-038) | Herramientas visuales alrededor del código, si un juego las pide. | Por decidir (editor de mapas, visor de recursos…). | Un proyecto creado en código no necesita Studio para ejecutarse. |
| **1.0 — Versión estable** | Motor documentado y distribuible. | Estabilidad de API, empaquetado de juegos, demostraciones, guías de migración y compatibilidad comprobada. | La documentación y la matriz de pruebas permiten a un tercero crear y publicar un juego sin apoyo directo del equipo. |

Las capacidades que antes se asignaban a 0.1 pueden moverse de fase si el arcade demuestra que no son necesarias. No se crean módulos vacíos para anticipar versiones futuras.

## 7. Plan detallado para 0.0 y 0.1

### 0.0 — Decisiones que deben probarse

- Elegir distribución y rango de versiones de Pygame tras instalar y ejecutar un prototipo en ambos sistemas objetivo.
- Definir el ciclo `init → start → eventos → update(dt) → transición si aplica → draw → presentar → stop → cerrar`, incluidos errores y cierre de ventana.
- Definir quién posee una entidad, cómo se representa la posición y cuándo se aplican las altas, bajas y transiciones de la única escena activa.
- Probar carga y errores de recursos con rutas relativas al proyecto.
- Especificar el punto de acceso avanzado a Pygame.
- Formalizar licencia y permisos de uso antes de la primera publicación pública.

### 0.1 — Entregables

1. Paquete instalable del motor y ejemplo mínimo ejecutable.
2. Juego arcade inspirado en Space Invaders, pequeño y completo: nave con movimiento horizontal, disparos, enemigos, detección rectangular de impactos, puntuación y pantalla inicial y final o reinicio. Sus recursos visuales serán propios o tendrán licencia compatible.
3. Tutorial que construya ese juego en pasos y explique cada clase y método de ciclo de vida.
4. Referencia de API para los objetos públicos de 0.1.
5. Pruebas automatizadas del ciclo de vida, las transiciones de escena y los contratos que puedan verificarse sin pantalla; prueba manual documentada en Linux y Windows para ventana, entrada y cierre.
6. Registro de decisiones de arquitectura y guía de contribución.

## 8. Sistema de documentación

La documentación es un entregable de cada versión, no una tarea de cierre. Cada capacidad pública debe incluir:

- **Inicio rápido:** instalar, crear, ejecutar y resolver los primeros errores.
- **Tutoriales progresivos:** un juego pequeño terminado, con objetivos visibles por capítulo.
- **Guías prácticas:** tareas como cambiar de escena, cargar un sprite o mapear una acción de entrada.
- **Referencia de API:** firmas, tipos, unidades de medida, valores por defecto, orden de llamadas, excepciones y ejemplos ejecutables.
- **Explicaciones de diseño:** qué sistema posee cada responsabilidad, por qué existe y cómo se conecta con los demás.
- **Compatibilidad y migraciones:** plataformas comprobadas, versiones de dependencias, cambios de API y rutas de actualización.

Para estar **preparado para agentes de IA**, el repositorio tendrá un mapa breve de directorios, contratos de los subsistemas, ejemplos canónicos que funcionen, comandos de instalación y pruebas, decisiones de arquitectura registradas y una convención clara para ampliar la API. Un archivo de instrucciones para agentes podrá apuntar a esas fuentes; no sustituirá la documentación humana. Los ejemplos y sus salidas esperadas se verificarán mediante integración continua cuando sea posible. Ningún agente debe tener que deducir el orden de los métodos de ciclo de vida desde el código interno.

## 9. Calidad y compatibilidad

- Las pruebas unitarias cubrirán las reglas del motor que no requieren pantalla ni audio real.
- Las pruebas de integración cubrirán el juego de referencia, recursos y transiciones importantes.
- Las comprobaciones manuales documentarán ventana, entrada, sonido y empaquetado en Linux y Windows.
- Los fallos deben mostrar mensajes accionables; las excepciones del juego no se silencian.
- La API pública tendrá una política de cambios y obsolescencia antes de 1.0.
- La compatibilidad con macOS, web, mandos, física avanzada y exportación se evaluará por separado; no son requisitos de 0.1.

## 10. Decisiones abiertas

| Decisión | Momento límite | Criterio para resolverla |
| --- | --- | --- |
| `pygame-ce` u otra distribución y versiones de Python | Cierre de 0.0 | Instalación, soporte y ejecución comprobados en Linux y Windows. |
| Permiso adicional a GPL 3.0 solo para juegos con licencia propia | Antes de publicación pública | Texto de licencia revisado y ejemplos claros de distribución. |
| Nombre y reglas de la API avanzada de Pygame | Cierre de 0.0 | Un caso avanzado funciona sin apropiarse del bucle del motor. |
| Detalles del juego tipo Space Invaders | Inicio de 0.1 | Mecánicas mínimas que ejerciten teclado, sprites, colisiones y pantallas sin física avanzada. Resuelto por D-020. |
| Modelo de coordenadas y tiempo | Cierre de 0.0 | Unidades documentadas y comportamiento consistente en ejemplos y pruebas. |
| Serialización y formatos de escena | Antes de Studio | Un proyecto de código puede aprovechar Studio sin alterar su ejecución. |

## 11. Próximo paso

El [contrato de la API al estilo de LÖVE](docs/contrato-api.md) (D-022, D-029) y el juego Invasores de PyPex ya funcionan y están probados sin pantalla en Linux. La revisión visual en Linux y el tutorial (P01-04) están hechos; para cerrar 0.1 faltan Windows y la matriz de plataformas (P01-05) y la licencia (P00-07). En paralelo se desarrolló 0.2: audio, mapas de mosaicos, cámara, animaciones y choques con el escenario (D-023 a D-028), el juego de plataformas Brinco y su [tutorial](docs/tutorial/brinco.md); todas sus tareas están cerradas en Linux y, como 0.1, falta Windows (ver el [plan de 0.2](docs/plan-0.2.md)). 0.3 está en marcha según su [plan](docs/plan-0.3.md): el tercer juego es Fortín, de defensa de torres ([diseño](docs/diseno-defensa.md), D-030), sin física (D-031); el ratón, las formas, la búsqueda de caminos, las partículas y las ayudas de interfaz ya están (D-032 a D-035), y Fortín se puede jugar entero, con su [tutorial](docs/tutorial/fortin.md); todas las tareas de 0.3 están cerradas en Linux y, como en 0.1 y 0.2, falta Windows. 0.4 sigue su [plan](docs/plan-0.4.md) y el [diseño de sus herramientas](docs/diseno-herramientas.md), aprobados el 13 de diciembre de 2026 (D-036, D-037): el comando `pypex` (`new`, `run` con `--watch`, `--stats`, `--profile`, `--headless`, `--frames`, `--screenshot` y `--seed`, `doctor` y `version`), mensajes de error que señalan la línea del juego y la [guía de inicio rápido](docs/inicio-rapido.md); todas sus tareas están cerradas en Linux y falta, como siempre, Windows. 0.5 cambió de alcance a petición del usuario (D-038): en lugar de Studio, **estructura desde el código**: escenas opcionales con `px.scene` (D-039), Fortín reorganizado en escenas y la [guía de escenas](docs/tutorial/escenas.md), según su [plan](docs/plan-0.5.md) y su [diseño](docs/diseno-escenas.md); cerrada en Linux salvo la prueba manual del usuario, y falta Windows. El [plan de tareas](docs/plan-0.0-0.1.md) ordena ese trabajo y el [registro de decisiones](docs/decisiones/README.md) conserva los acuerdos.

---

**Documento de origen:** [pypex.md](pypex.md). Este plan conserva su visión y sustituye las fechas ilustrativas por resultados verificables. Las propuestas técnicas pendientes están marcadas como tales.
