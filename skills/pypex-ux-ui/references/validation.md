# Auditoría y validación UX/UI

## Evidencia
Diferenciar inspección de diseño, prototipo, test automatizado, test runtime, medición de rendimiento, playtest humano. Para cada comprobación: versión/build, hardware/plataforma, resolución/ratio/scale, input, estado, procedimiento, resultado esperado/observado y evidencia (captura/log/medición si real). Mark pass/fail/not run/not applicable. Sin ejecución, no marcar pass de runtime.

## Matriz mínima adaptativa
- resolución lógica y dispositivo real objetivo, tamaño mínimo, ratio estrecho/ancho soportado, ventana/resize, UI scale, safe area y pixel snapping.
- normal, vacío, datos extremos, texto largo/pseudolocalizado, critical, disabled, focus/selected/hover, error/loading, modal, volver, cambio de escena/device, input simultáneo/rápido, desconexión cuando aplica.
- fondo claro/oscuro/gameplay intenso, capturas exactas y distancia de visualización.
- keyboard/mouse/controller/touch según soporte, foco inicial y retorno, orden direccional, sin deadends, input no filtrado.
- contraste, estado no color solo, tamaño de texto/hit areas a tamaño real, configuración reduced motion y otros ajustes soportados.
- eventos de estado (nulo y límites), repetición, pausa/resume, rendimiento comparado con baseline; validar no se altera gameplay.

## Playtest orientado a tareas
Reclutar jugadores representativos cuando sea posible. Definir consentimiento, tarea neutral (no decir dónde está el botón), éxito observable, entorno, muestra, métrica y criterio previo. Ejemplos: localizar un recurso; equipar elemento sin error; interpretar cooldown; cambiar ajuste y volver sin perder estado. Medir tiempo de tarea, tasa de éxito, errores/backtracks, solicitudes de ayuda, recall de iconos y legibilidad durante acción. Usar mediana/rango y contexto con muestras pequeñas, no conclusiones universales. No fabricar jugadores, métricas ni porcentajes. Si no se puede probar, entregar protocolo y riesgos por validar.

## Clasificar impacto
- Crítico: bloquea acción esencial, pérdida involuntaria grave, input atrapado o información necesaria imposible de recuperar.
- Alto: confusión, error frecuente o dificultad significativa en tarea clave.
- Medio: afecta fluidez/claridad en caso específico.
- Bajo: detalle de acabado sin impedir tarea.
Cada hallazgo: ID, severidad y confianza separadas, contexto y reproducción, observación, impacto jugador, causa confirmada o hipótesis, propuesta, acceptance, dueño/prioridad. Priorizar bloqueo/legibilidad/control antes del polish. No puntuar alto una interfaz solo por estilo.

## Acceptance ejemplo
"En la resolución mínima soportada, con texto largo y mando, la pantalla de inventario debe permitir alcanzar todas las acciones visibles, mostrar focus diferenciado, cerrar con acción de volver y restaurar selección sin recorte del nombre o costo." No aceptar "se ve bonito". 
