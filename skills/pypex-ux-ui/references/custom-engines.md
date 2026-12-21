# Motores propios y otros frameworks

No imponer patrones específicos de Godot, Unity o Unreal. Leer documentación y código de la versión real: rendering, input, coordenadas, timing, camera, assets, font/locale, scene/lifecycle, event loop y tests. 
- Identificar si API de UI es retained/immediate mode, si hay layout, clipping, scissor, hit-testing, z-order, focus, eventos y accesibilidad soportada. Diseñar adaptador mínimo para componentes que existen.
- Para retained: mantener estado visual, invalidación de layout y redraw, lifecycle y reutilización. Para immediate: separar datos persistentes, ids estables y foco/captura; medir coste por frame.
- Resolver datos/acciones y ownership, render y hit-test con la misma transformación, layout con safe area y tamaño lógico. Usar viewport local para split screen.
- Si no existe UI, proponer opciones (capa mínima propia, integración compatible, framework externo), explicar costo/dependencias y no construir un motor paralelo sin autorización.
- Especificar pseudocódigo marcado como propuesta si no se conoce API. Para motores concretos adicionales verificar versión y documentación oficial.
- Validar componente mínimo con estados, input y escalado antes de extender; ejecutar suite, revisar capturas y costos; identificar límites de tecnología (p.ej. soporte de texto bidireccional o lectura de pantalla).
