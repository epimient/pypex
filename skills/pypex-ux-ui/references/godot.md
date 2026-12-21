# Godot UI

Primero comprobar versión, project.godot, escenas, UI y Input Map. Consultar documentación oficial de esa versión si API y comportamiento no son evidentes.

- Utilizar Control y Containers donde conviene, size flags, mínimos, anclas/offsets según padre; evitar posicionar hijos manualmente donde container gobierna layout. CanvasLayer para screen-space según escena, sin asumir un layer universal. UI en SubViewport si arquitectura lo pide.
- Centralizar Theme/Theme overrides y StyleBox/recursos cuando existen. Para ilustración escalable elegir NinePatchRect/StyleBoxTexture o equivalente tras verificar soporte y slices. Import pixel art con filtrado apropiado a configuración.
- Evaluar content scale/stretch de proyecto, viewport, resolución lógica y ratio; comprobar en juego y bajo texto largo.
- Usar signals o adaptadores del estado existente; no introducir autoload innecesario. Desconectar/liberar y restablecer foco al cambiar escena. Revisar mouse_filter y gestión de input en Control; asegurarse de que la GUI consume lo que corresponde (sin bloquear controles necesarios). Definir focus neighbors y testear con acciones mapeadas y menú dinámico.
- Usar AnimationPlayer/Tween o sistema existente para transiciones con cancelación y settings de motion; no duplicar templates. 
- Handoff: árbol de escenas/nodos, Theme, anchors/containers, señales, acciones, recursos, propietario del input, pause/process mode, test de escena real, capturas. No prescribir nombres de métodos sin verificar versión. Verificar estado visual con teclado y mando, no solo editor.
