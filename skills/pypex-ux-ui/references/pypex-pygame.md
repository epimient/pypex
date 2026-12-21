# PyPex y pygame-ce

PyPex es un motor 2D propio que evoluciona. Tratar como fuente de verdad el repositorio entregado, su versión, ejemplos, documentación y pruebas. No asumir que existen Scene, UIManager, Widget, Button, Label, Theme, Signal, ni métodos concretos en PyPex solo por analogía con otro motor. No afirmar haber inspeccionado su repositorio si no se ha hecho. Para pygame-ce directamente verificar módulos/versiones y soportes de fuentes, escalado e input.

## Discovery 
- Localizar el punto de entrada, paquetes importados, ejemplos de inicialización, ciclo update/render/event, resolución lógica, transformación a ventana, input, render order, escena y lifecycle.
- Identificar sistema UI actual, API pública y convenciones; si falta capacidad, proponer extensión localizada (y explícitamente NUEVA), no una API inventada.
- Evitar introducir una segunda event loop o llamar al mecanismo de eventos de forma que consuma la cola que usa el motor. Usar eventos encaminados por el loop existente. Respetar tiempo delta, pausa y orden de escena.

## Modelo portable
Aplicar si compatible con arquitectura existente, pseudocódigo (no API PyPex):
```text
process input from engine -> active UI layer consumes mapped actions
game handles unconsumed gameplay actions -> game updates authoritative state
presentation sync(snapshot/events) -> layout only if dirty
draw world -> draw HUD -> draw active panels/modals -> present
```
Un widget lógico dispone de bounds, visible/enabled, focusability, render y handler de acciones, no necesariamente una clase nueva. Determinar si el sistema ya implementa layout, theme y eventos. Reusar cache de texto, iconos preescalados/atlas y superficies convertidas apropiadamente tras inicializar display; invalidar por cambios de font/texto/DPI/size/theme, no cada fotograma. Para barras renderizar fill dinámico; no prehornear valor. Si pygame-ce usa Surface/Rect, medir fuentes y textos, comprobar alpha y clipping. Si integra render propio, seguirlo.

## Coordenadas
Si se hace letterbox con canvas lógico (W,H) y viewport efectivo (vw,vh) offset (ox,oy): scale por política definida y real; para escala uniforme s, screen=(ox+x*s,oy+y*s), inverse=(screen- offset)/s. Ignorar hit-test fuera de viewport. Para pixel art, preferir upscale entero cuando ventana lo permite, revisar comportamiento si no lo permite; el cálculo real debe coincidir con renderer, no con una escala teórica distinta. Probar clicks en bordes, resize, foco con teclado/mando y retorno tras modal. Conservar unidades lógicas en diseño.

## Handoff típico
Describir archivos reales y candidatos: escena/pantalla, componentes reutilizables, theme/token config, input adapter, asset manifest, tests. Validar con arranque y ejecución del ejemplo real, pruebas de lógica y, si disponible, capturas del render; entorno headless o driver dummy no representa sensación de juego física. Comprobar importación de PyPex desde su entorno y no modificar núcleo solo para un HUD si puede usar extensión del proyecto.
