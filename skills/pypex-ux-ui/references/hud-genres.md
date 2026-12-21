# HUD, perspectiva y género

## Diseñar desde el gameplay
1. Capturar gameplay representativo sin UI y en varios estados: quieto, movimiento, acción intensa, cambio de cámara, fondo claro/oscuro. Si no hay captura, preparar un contexto marcado ficticio.
2. Marcar zonas de búsqueda (jugador, enemigo, objetivo, plataforma, mira) y áreas reservadas por cámara. Protegerlas sin imponer un HUD estándar de esquinas.
3. Clasificar señales: persistentes solo por urgencia/frecuencia; contextuales, temporales, bajo demanda. Mostrar estados listos, faltantes, críticos y expirados. No ocultar peligros y nunca retrasar la información crítica por animación.
4. Agrupar por relación. Usar redundancia visual no distractora (forma/icono/texto), contraste en escenarios extremos y cambios delimitados.
5. Definir aparición, permanencia, animación, prioridad, colisiones entre avisos y descarte. Limitar simultaneidad y evitar acumulación de popups.
6. Probar o simular carga visual real, condiciones de baja vida, recursos extremos, incremento de puntuación, cambio de arma, jefe y cambio de dispositivo solo cuando existan.

## Tipos de UI
Diegética: objeto reconocible en el mundo (instrumento). Espacial: señal en espacio 3D que no existe para el personaje. Meta: efecto de estado del personaje en pantalla. Screen-space no diegética: panel/tipografía superpuesta. Seleccionar o mezclar según lectura, oclusión, cámara y accesibilidad; usar fallback para datos ocultos o ilegibles.
 
| Caso | Proteger | Priorizar | Evitar |
|---|---|---|---|
| Top-down arena | campo alrededor del jugador | vida/acciones listas, alerta direccional si procede | texto flotante que cubre hordas |
| Isométrico | selección y silhouettes | objetivos contextualizados, alcance | solape de etiquetas |
| Side-scroller | trayectorias/plataformas | estado compacto, tiempo/objetivo si existe | zonas bajas que ocultan saltos |
| FPS/tercera persona | retícula, targets, visión periférica | estado de recursos y amenazas | indicadores permanentes en el centro |
| RPG | zona de lectura/decisión | comparaciones, descripciones y recursos | densidad excesiva en combate |
| Roguelike | movimiento y encuentros | estado de run, recompensas y sinergia | comparaciones vagas o irreversibles sin avisar |
| Estrategia/gestión | tablero | selección múltiple, contexto y planificación | paneles que impiden lectura o cambios de selección |
| Horror | visibilidad esencial y tensión | señales discretas con recuperación accesible | esconder información vital por inmersión |
| Simulación | actividad principal | instrumentos/contexto y estados | telemetría no accionable |
| VR | mundo y comodidad | interfaces ancladas, interacción y lectura a distancia | HUD fijado a la cabeza, movimiento forzado; validar dispositivo y comodidad |

Tratar género y cámara como dimensiones combinables, no plantillas. Probar cámaras y zonas con split-screen/cooperativo si aplica, asignar propietario y usar viewport local. En ultrawide permitir agrupación útil, no obligar a mirar el borde lejano. Para pantallas cinematográficas preservar safe area y subtítulos.
