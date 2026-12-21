# Wireframe, mockup y prototipo

## Fidelidad y formato
- Wireframe: cajas/etiquetas, proporciones, jerarquía, focus, navegación y safe zones. Establecer tamaño base y coordenadas. Entregar esquema visual renderizado si la tarea lo requiere. Para opción textual, indicar sin imagen.
- Mockup hi-fi: paleta y tipografía, materiales, estados, fondo jugable y datos representativos. A escala de salida, no un poster de marketing. Mostrar un estado realista y al menos un estado crítico/alternativo relevante; no forzar pantallas extra.
- Prototipo interactivo: navegación y estado simulado, acciones funcionales para comprobar flujos. Indicar que no está integrado. Usar HTML/CSS/canvas o motor cuando corresponda; no confundir prototipo web con UI final del juego. 
- Implementación: componentes realmente conectados a sistemas de juego, no captura ni imagen interactiva falsa.

## Proceso
1. Fijar canvas, dispositivos, zona de acción y safe area. Usar snapshot del juego del usuario si autorizado/disponible; si no, crear contexto visual original marcado como ficticio.
2. Diagramar layouts alternativos solo si hay decisiones sin resolver; seleccionar según tarea, visibilidad y arte.
3. Utilizar herramientas visuales disponibles para bocetos o mockups solicitados. En generación de imágenes pedir arte original para fondo, marco, insignia o concepto; no depender de texto perfecto generado. Diseñar labels/medidas/editabilidad por separado.
4. Reproducir el diseño de forma determinista con elementos independientes (p.ej. layout vectorial cuando se solicite, código UI o imágenes exportadas). No convertir toda la UI en una textura plana. 
5. Revisar el mockup renderizado: valores y grafías, alineación, contraste en los extremos, espacios útiles, colisiones, estados, legibilidad a escala. Comparar con wireframe; corregir. 
6. Exportar versión y resolución, aclarar qué es placeholder; adjuntar spec y próximos pasos de implementación si se piden.

## Prompt de concepto original
Usar únicamente cuando haya herramienta de generación visual:
"Concepto de interfaz original para [género/cámara], canvas [ratio y resolución objetivo], ambiente [propio], prioridad [dato/acción], distribución [zonas], elementos [lista], área libre de UI [zona], sistema visual [material/forma/paleta], estado [representativo], dejar superficies limpias donde deberán componerse labels precisos posteriormente. No logos, ni composición/arte reconocible de juego existente, no texto ficticio necesario para entender el mockup."

Si la herramienta no permite tamaño exacto, informar tamaño real y plan de exportación; no afirmar dimensiones no verificadas. Para iconos, solicitar elementos separados fondo uniforme/transparente si disponible y verificar alfa. Si no hay capacidad de imagen, entregar wireframe dibujado/prototipo y descripción de estilo; no simular arte producido.

## Handoff visual
Asociar cada rectángulo a ID y componente; especificar base lógico, anclas, pivot, offsets, responsive rule, capas, medidas mínimas, fuentes, estados, assets y fuentes de datos. Un mockup con texto de ejemplo debe distinguir datos ficticios frente a mecánicas reales. Entregar archivo fuente editable cuando se ha creado y render si existe; distinguir entregados de pendientes.
