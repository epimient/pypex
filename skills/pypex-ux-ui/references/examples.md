# Casos de aplicación (todos ficticios)

## HUD de horror top-down
Entrada: juego original con salud y recurso de esquiva confirmado, 320×180 lógico, PC+mando. Objetivo: leer el estado sin ocupar centro durante hordas. Propuesta: salud compacta contrastada y persistente, esquiva contextual cercana a salud cuando recarga y señal lista por forma/etiqueta; evitar minimapa si no existe navegación. Wireframe sobre zona central libre, valores de ejemplo. Arte oscuro original con borde mineral discreto, icono de acción propio. Pruebas en fondo oscuro, combate, baja salud, cambio de input, integer scale y resolución menor. No añadir sangre/arma/equipo por inferencia del género. 
   
## Roguelike — elegir mejora
Entrada: tres ofertas y elección irreversible confirmadas. Flujo: evento → opciones legibles sin navegar por submenús → foco inicial estable → comparar efecto/costo/unidad → confirmación si realmente irreversible y significativa → estado autoritativo → regreso a juego. Si mundo no pausa, considerar riesgo y UX, no cambiar regla sin consultar. Probar oferta bloqueada, texto largo, foco antes y después, cancelar cuando permitido. Arte original y contraste; no calcar carta de un juego existente.

## Inventario multiplataforma
Entrada: items equipables, stack y mando; pantalla con 4:3/16:9 y versión touch. Diseñar grid+detalle en ancho amplio, grid seguido de detalle en ancho reducido, focus por ID y retorno al slot, comparar actual/candidato y mostrar razón de incompatibilidad. Touch con gesto opcional y acciones accesibles. Inventario vacío mantiene back, item eliminado actualiza focus, compra/uso confirma si necesario con datos del modelo. Handoff: medidas, focus graph por viewport, acciones mapeadas, eventos, JSON de spec y manifest. Medir éxito al equipar y errores.

## Auditoría con solo captura
Identificar observaciones visibles (contraste aparente, agrupación, recorte), hipótesis de input y estado nunca vistas. Pedir capturas de otros estados o acceso al proyecto si necesario. Recomendar pruebas y no afirmar que UI es funcional, que focus no existe ni que los jugadores fallan. 
