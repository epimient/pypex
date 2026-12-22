# Instrucciones para agentes que trabajan en PyPex

## Orden de lectura

1. `README.md` y `PLAN_MAESTRO_PYPEX.md` para visión y alcance.
2. `docs/decisiones/README.md` para acuerdos vigentes y cuestiones abiertas.
3. `docs/arquitectura.md` y `docs/contrato-api.md` antes de tocar el núcleo.
4. La tarea concreta en `docs/plan-0.0-0.1.md` y `CONTRIBUTING.md`.

Si un documento antiguo contradice uno vigente, no mezcles ambas reglas. Registra el conflicto en la tarea y sigue el orden de autoridad: decisión aceptada más reciente, documento maestro, contrato de la versión y, por último, borrador `pypex.md`. Si una decisión afecta a varias tareas, actualiza primero el contrato y registra la decisión.

## Cómo tomar una tarea

- Escoge una tarea con dependencias terminadas y declara su identificador y alcance.
- Inspecciona los archivos relacionados antes de editar. No presupongas que un módulo o comando ya existe.
- Implementa solo la capacidad y las pruebas necesarias para el criterio de aceptación de esa tarea. No crees módulos futuros vacíos.
- Conserva la separación entre motor, juego de ejemplo y futuro Studio. PyPex controla ventana, bucle, eventos y presentación del fotograma.
- Las firmas de `docs/contrato-api.md` están validadas por pruebas en Linux; Windows sigue pendiente. Las funciones nuevas se marcan con la versión en que aparecen («desde 0.2»). No cambies una firma pública en silencio: registra motivo, ejemplo afectado y prueba.
- Sigue la filosofía de LÖVE (D-022): los juegos son funciones `load`, `update(dt)` y `draw` ejecutadas por `px.run()`. No añadas clases, escenas ni registros obligatorios al camino principal. La entrada normal usa `px.keyboard.is_down(...)` y `keypressed(key)`. El acceso directo a Pygame (`px.graphics.get_surface()`) es excepcional, explícito y documentado.
- No atribuyas a 0.1 capacidades previstas para 0.2 o posteriores.
- Licencias (D-040): el motor es MPL-2.0; la plantilla, los ejemplos, los juegos y los tutoriales, 0BSD; la documentación, CC BY 4.0; las imágenes y sonidos de ejemplo, CC0. Un archivo nuevo hereda la licencia de su carpeta según `REUSE.toml`; los `.py` nuevos de `src/pypex` y `tests` llevan la cabecera SPDX de los demás. No añadas código ni recursos de terceros sin registrar su licencia. El paquete se llama `pypex-engine` en PyPI y se importa como `pypex` (D-041); no lo publiques sin que el autor lo pida. Las contribuciones llevan `Signed-off-by` (DCO, D-043).

## Idioma de la documentación

Redacta en español los documentos, tutoriales, explicaciones, diagramas y textos descriptivos de los ejemplos. Conserva exactamente los identificadores de la API de Python, nombres de paquetes y archivos, rutas, comandos, opciones y texto legal. Si documentas una función cuyo nombre está en inglés, explica su uso en español sin cambiar su firma. Esta regla afecta a la documentación; no exige traducir el código existente.

## Entrega de cada tarea

Explica qué cambió, qué contrato cumple, qué verificaste y qué queda por comprobar. Una tarea de código debe actualizar sus ejemplos o documentación afectados. Usa los comandos reales disponibles en el repositorio; `CONTRIBUTING.md` describe la política de verificación. Si Linux o Windows no está disponible, registra el sistema probado y deja visible la comprobación pendiente. Añade además la entrada correspondiente en `docs/bitacora.md`, con la evidencia que permite a otro agente revisar el cierre sin repetir todo el trabajo.

Para auditar el motor entero, sigue `.agents/skills/auditar-pypex/SKILL.md`; deja el informe en `docs/auditorias/`.

## Bitácora de trabajo

Todo agente que cierre una tarea debe añadir una entrada en `docs/bitacora.md` antes de darla por terminada. La bitácora **solo admite entradas nuevas** y permite que otro agente revise el trabajo sin reconstruirlo desde el código.

Cada entrada incluye:

- Fecha, identificador de tarea y objetivo.
- Archivos creados, modificados o eliminados.
- Comandos ejecutados y su resultado real (pruebas, ejecución, instalación).
- Contrato o decisión aplicada, y cualquier cambio de API pública.
- Incidentes, errores encontrados y cómo se corrigieron.
- Verificaciones realizadas, sistemas probados y pendientes explícitos.
- Commits asociados, si existen.

Reglas:

- Una entrada cerrada no se reescribe; un cambio posterior se añade como entrada nueva que la sustituye.
- Una tarea no se declara terminada si su entrada falta o no incluye evidencia.
- La bitácora no sustituye a las decisiones, el contrato ni las pruebas: los enlaza.
- Al revisar una tarea ajena, el revisor añade una entrada nueva con el mismo formato y un veredicto: `aceptada`, `aceptada con observaciones` o `rechazada`, indicando qué evidencia comprobó.

## Colaboración entre agentes

Divide trabajo por archivos o módulos con dueño claro. Integra primero las tareas base del plan y después las dependientes. Si dos agentes necesitan cambiar el mismo contrato público, resuelvan la firma y la semántica en la documentación antes de paralelizar la implementación. Las decisiones técnicas locales pueden tomarse en la tarea; los cambios de alcance, licencia, plataforma o API pública requieren una decisión registrada.
