# Arquitectura UX de juegos

## Descubrimiento basado en decisiones
Para cada elemento, construir tabla: señal → decisión del jugador → ventana temporal → fuente de estado → prioridad → capa → visibilidad → fallback. Ejemplo ficticio: enfriamiento → decidir si esquivar → antes de la próxima amenaza → temporizador autoritativo → crítico bajo combate → HUD contextual → icono + contador/estado listo. Si no existe esquiva, no diseñarla. Separar pequeña información momentánea de gestión de largo plazo.

Identificar bucle de juego y segmentar (explorar, detectar, actuar, resolver, recompensa, gestionar). Analizar cámara, control y zonas donde se busca la acción. Inventariar las pantallas por intención, no por cantidad de widgets. Usar mapa de estados: arranque, menú, juego, transición, pausa, diálogo, inventario, final; separar overlays no modales y modales.

## Carga cognitiva aplicada
- Proximidad, similitud y región común (Gestalt): agrupar recursos relacionados con su acción; dejar respiración entre funciones; no agrupar solo por estética.
- Affordances y significantes: un elemento seleccionable debe comunicarlo por forma/estado/foco; explicar un botón deshabilitado cuando afecte la tarea.
- Fitts como heurística: hacer objetivos frecuentes accesibles y alcanzables; mouse, touch y mando tienen interacciones distintas. No extrapolar dimensiones de desktop al teléfono.
- Hick y carga cognitiva como heurísticas: organizar opciones por propósito, reducir ambigüedad, facilitar comparación; no imponer un número mágico de botones.
- Reconocimiento sobre recuerdo: mostrar el control activo y contexto de una opción; permitir revisar información aprendida, objetivo, efecto y costo.
- Divulgación progresiva: resumen primero, detalle bajo demanda; no esconder condición crítica o consecuencia de una acción.
- Prevención y recuperación: validar antes de confirmar, permitir cancelar, conservar contexto tras cerrar diálogo, explicar fallo y ruta de salida. Confirmar acciones irreversibles, no cada acción rutinaria.
- Heurísticas no son leyes universales ni sustituyen pruebas de jugadores.

## Flujos y estados
Modelar cada pantalla como estado: entry/exit, acción primaria, acciones secundarias, foco inicial, regreso, condiciones de bloqueo, persistencia, input capturado, pausa. Diseñar ruta feliz y rutas de fallo. Ejemplo: inventario → equipo seleccionado → vista comparación → confirmar → actualización autoritativa → foco vuelve al slot; cancelar vuelve sin cambiar datos. Conservar selección/scroll al regresar cuando tenga sentido.

Concentrar confirmaciones de operaciones destructivas donde el usuario entiende consecuencias y nombre del objetivo; evitar manipulación, botones engañosos o cancelación confusa. Para jugadores nuevos, representar la intención con texto además del símbolo cuando sea ambiguo.

Casos mínimos por pantalla: inicial/normal, selección/foco, vacío, imposible/deshabilitado (+ razón), actualización, error, salida/retorno. En pantallas asincrónicas añadir carga, timeout, reintento y datos obsoletos; comunicar si juego sigue activo.

## Evidencia y decisiones
Diferenciar observación (p.ej. la barra tapó un ataque en una captura), hipótesis (podría pasar desapercibida) y prueba (medición bajo condiciones concretas). Comparar alternativas con tarea, legibilidad, identidad, esfuerzo, compatibilidad y riesgos. Resolver UX antes de ornamentación. No asumir que todos los juegos necesitan mapa, monedas, minimapa, tutorial o árbol de habilidades.
