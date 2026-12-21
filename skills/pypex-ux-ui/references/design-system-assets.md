# Design system y producción de assets

## Tokens
Separar tokens primitivos (colores, spacing, familias) de roles semánticos y de componente. Ejemplo: color.neutral.900 → color.surface.panel → inventory.slot.fill. Valores base en unidades lógicas, documentar mapeo a viewport/DPI. Definir spacing, tipografía, bordes/radios, outline de focus, capas z, opacidad, ease y duración. Temas: variables para escala, contraste, reduced motion, dispositivos (si existen).
 
## Componentes
Catalogar ID, propósito, anatomía, variante/tamaño, estado, layout mínimo/máximo, hit area, navegación y feedback, props/data, eventos, iconos/asset y reuse. Priorizar botón, panel, tabs, barra, slot, tooltip, modal, list row, slider, toggle, notificación; limitar variantes sin razón de uso. Evitar copiar layouts de pantalla separados cuando comparten elementos. Para barra: fill dinámico anclado, valor textual opcional, min/max/zero/overflow, animación sin falsear valor, fondo y borde. Para inventario: overlay de cantidad, icono, rareza no solo color, selección, disabled y foco independiente.

## Pipeline
Inventariar assets requeridos, reusar arte autorizado, producir/solicitar arte original en piezas separadas, verificar archivo real. 
| Asset | Entregar |
|---|---|
| UI background / textura | PNG o formato del motor, dimensiones, alpha, tile/cover |
| Icono/botón | PNG transparente o SVG si pedido/soportado, tamaño lógico, padding, variantes |
| Panel/marco | nine-slice separado, márgenes L/T/R/B, centro tile o stretch explícito |
| Barra dinámica | marco + fill + máscara si necesita; nunca hornear el valor |
| Pixel art | PNG base entero, nearest, atlas sin bleeding, alpha correcto |
| Sprite atlas | manifest de nombres, rect x/y/w/h, padding y pivote; revisar cada tile |
| Motion | datos de tween/animación o spritesheet con orden/duración/frame count |
| Tipografía | familia, peso, ruta disponible, licencia, glyphs, fallback |
| Mockup | PNG y fuente editable si se creó; resolución real |
| Tokens | JSON o recurso equivalente, roles y unidades |
| Documentación | Markdown/JSON; acceptance y estado de cada archivo |

Definir nombres semánticos (p.ej. ui_inventory_slot_focus.png), carpeta del proyecto real, formato de import, color space y compresión razonables, padding del atlas, transparencia sin halos, tamaños y escalado. No afirmar licencias no verificadas; registrar origen, autor/permiso y estado pendiente. No usar capturas de interfaces de terceros como assets distribuidos. La imagen generada es un concepto o asset candidato hasta inspeccionar. Verificar transparencia, bordes, centrado, contraste, tamaño, variantes y que versiones visuales no se sustituyan por texto renderizado con datos falsos.
