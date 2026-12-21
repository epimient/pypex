# Unreal UI

Comprobar versión, sistemas existentes de widgets/input, C++/Blueprints, proyecto, DPI y plataformas. Verificar docs oficiales según versión y plugins habilitados.
- UMG/Widget Blueprints: layout con panels, anchors/alignment/size, DPI scaling, safe zone y capas cuando proceda. Common UI solo si instalado o aprobado, no asumirlo universal. No inflar Widget Tree ni reconstruir widgets sin necesidad.
- Enhanced Input / Common Input / sistema existente: acciones y glyphs, focus, stack de activatable widgets si stack real lo admite, input mode, cursor y restauración al cerrar. Definir navegación de teclado/mando.
- Vincular estado autorizado a widgets vía eventos/delegados o patrón del proyecto; evitar bindings costosos por tick si hay actualizaciones explícitas. Gestionar lifecycle y subscripciones; separar reglas del juego.
- Verificar recursos Slate/brush/textures y nine-slice/style según versión; no prescribir clases/métodos no confirmados.
- Handoff: nombre/ruta de Widget Blueprint o clase C++ (existente o propuesta), hierarchy, anchors/panel, styles, action mappings, event/data, modal stack, test PIE/gamepad/viewport y packaging si disponible. 
