# Unity UI

Comprobar versión del proyecto, packages, escena, input y stack de UI existente (uGUI o UI Toolkit u otro). No introducir segundo stack sin justificación. Consultar documentación de la versión exacta.

- uGUI: Canvas/render mode, Canvas Scaler y referencia de resolución, RectTransform anchors/pivot, Layout Groups/content sizing cuando proceda, prefabs de componentes, sprites sliced y font assets existentes. Identificar rebuild frecuente antes de separar canvases; no adivinar costes.
- UI Toolkit: VisualElement, UXML/USS y documentación de runtime/versión; adaptar layout, navegación y eventos a soporte real. No asumir paridad entre editor y runtime.
- Revisar EventSystem, Input System/legacy, módulos de input y action maps existentes. Definir selección y restore, navegación explícita en layouts no triviales; prevenir click doble y input de gameplay por overlay.
- Binding desde state/eventos existentes; no reasignar UI cada frame sin motivo; manejar OnEnable/OnDisable o lifecycle equivalente, no duplicar listeners. Usar animaciones del proyecto y reduced motion.
- Handoff: escena/prefabs o UXML/USS, theme/tokens, InputAction refs reales, dependencias, datos y eventos, test Play Mode y builds representativos si disponibles. Probar entorno runtime y scaler; comprobar licencia de font/icon assets, no introducir paquetes que no se soliciten.
