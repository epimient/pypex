# Patrones de pantallas y sistemas

| Pantalla | Casos que debe cubrir si aplica |
|---|---|
| Menú principal | continuar solo si hay guardado válido; nueva partida, cargar, ajustes, salir según plataforma; foco inicial estable; versión/cuenta solo informativos útiles. |
| Pausa | reanudar primero, estado de pausa claro; si online no se pausa el mundo, señalarlo; retorno sin acciones filtradas al gameplay. |
| Ajustes | categorías correspondientes a capacidades reales; cambios pendientes, aplicar, revertir, restaurar por sección; recuperación segura si un cambio de display deja pantalla inutilizable; guardado explícito. |
| Inventario/equipo | cantidad/capacidad, selección, stack si existe, comparación actual vs candidato, requisitos, acción disponible y costo, espacio lleno, item inválido, filtro vacío. Arrastrar no puede ser única ruta cuando hay mando. |
| Crafting/tienda | recursos requeridos vs disponibles, receta/desbloqueo, confirmación si costo alto, transacción atómica, resultado, inventario lleno. |
| Mapa/minimapa | posición/orientación, límites, símbolos con leyenda, objetivo, zoom y pan, marcadores propios, mapa no descubierto, sin revelar información aún no obtenida. |
| Diálogo | hablante, texto, legibilidad, avance manual, opciones, consecuencia si conocida, historial/repetición si procede; ritmo, subtítulos, cancelar solo si mecánica permite. |
| Progresión | disponible vs bloqueado, dependencias, costos, consecuencias, cambios antes/después, confirmación de irreversible. |
| Recompensas/fin de run | resultado, motivo, recursos logrados, pérdida real y siguiente acción; evitar recabar acciones innecesarias. |
| Guardado/carga | slot, fecha formateada, estado corrupto/no válido, sobrescritura, progreso físico vs indicador ficticio, fallo o cancelación donde aplique. |
| Multiplayer | estado de sesión/conexión, jugadores listos, latencia/reintento cuando disponible, espectador/respawn, dueño de foco, chat/mute/report solo si soportado. |

## Menús
Dibujar árbol y rutas. No duplicar entradas a menos que reduzcan esfuerzo real. Ya dentro de una pantalla, conservar último foco al retornar, mostrar breadcrumb solo si orienta, asignar un botón volver coherente y diferenciar cancelar vs confirmar. Evitar scroll dentro de scroll. En listas dinámicas: mantener item por identificador, no índice; si se elimina, usar siguiente candidato lógico; cuando vacío, proveer acción de salida o filtro.

## Comparadores
Proporcionar dimensión y unidad comunes: beneficio y costo en columnas alineadas; signo de delta junto al valor, color más signo o flecha/etiqueta. Identificar equipado/candidato y requisitos. No inventar estadísticas o porcentajes. Usar truncado con tooltip accesible solo cuando detalle completo se pueda leer por todos los inputs.

## Overlay y prioridad
Separar mensajes críticos, confirmaciones modales, notificaciones no modales y feedback local. Una modal captura el input y gestiona retorno; un toast no bloquea foco. Definir orden de capas, TTL, cola/coalescencia, no competir con subtítulos. Si se interrumpe gameplay, documentar si simulation pausa (offline) o sigue (online). Evitar confirmación de cada cambio menor.
