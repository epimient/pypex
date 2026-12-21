# Arquitectura técnica y handoff

## Antes de editar
Leer AGENTS/instrucciones del proyecto, configuración, versión del motor, scripts y árbol UI, input, pantalla base, estilos y gameplay state. Identificar rutas y tipos reales. Buscar APIs y patrones existentes; consultar documentación oficial para la versión cuando haya duda. No generar clases ficticias presentadas como existentes. Mantener dependencias, nombres y estructura existentes. Si se pide solo diseño: documentar sin alterar código.

## Separación
Modelo/estado autoritativo del juego → snapshot/view model/adaptador de presentación → componentes → eventos de intención al controlador/sistema de juego → resultado autoritativo. UI no escribe inventario/vida/guardado directamente, salvo arquitectura explícita del proyecto que ya gestione ese contrato. Evitar variables globales nuevas si hay sistema de señales. Mostrar eventos de cambios o dirty flags, reasignar suscripciones al cambiar escena y liberarlas al salir. Tratar valor ausente, zero, NaN, límites y latencia; no afirmar guardado o compra exitosa antes del resultado.
  
UI overlay stack: world → indicadores espaciales → HUD → soporte de gameplay → panel → modal → notificaciones según prioridad. Determinar input capture y pausa para cada capa; no bloquear el frame loop. Definir hit-test, foco, restauración, navegación, action/glyph; controlar click-through al cerrar. Render order y hit-test order deben ser compatibles. Definir base y transform, safe areas, anchors, min/max, overflow. Layout dinámico por medición de texto y contenedores donde proceda, no por offsets absolutos para todas las resoluciones.
   
## Handoff
Por pantalla: ruta/ID previsto, dependencia real, base canvas, layout y anclajes, grafo de navegación, componentes/tokens, modelo/datos, eventos emitidos y escuchados, animación y cancelación, estados/error/fallback, manifest, accesibilidad/plataforma, criterios. Etiquetar rutas nuevas propuestas vs existentes. Por tarea: archivos a tocar, responsabilidad, secuencia, pruebas, cambios fuera de alcance. 
   
## Implementación
1. Preparar slice mínimo con mock state; renderizar en resolución y tamaño esperado.
2. Conectar estado real por adaptador/evento y comandos existentes. Probar estado normal, límite, nulo y transición.
3. Implementar input/foco/overlays y evitar propagación incorrecta. Probar volver y repetir, abrir/cerrar, cambiar escena y dispositivo.
4. Integrar tokens/assets importados y sus variantes, revisar imagen. Verificar escalado, idiomas y safe areas.
5. Medir rendimiento con herramientas de motor si disponible: baseline antes/después, CPU/GPU/frame time a escena representativa, redraw/layout rebuild, memoria/texturas, allocations. Evitar rebuild cada frame, recrear superficies y objetos, shaders caros y animaciones innecesarias. Mantener presupuesto real; no prometer FPS.
6. Ejecutar pruebas del proyecto y revisar diff; distinguir test estático, ejecución sin render, render y playtest humano. No reescribir gameplay ni crear subsistemas no pedidos.
