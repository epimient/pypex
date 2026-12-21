# Accesibilidad, plataforma y resolución

Definir mínimos y probar a tamaño real del dispositivo. No confundir contraste calculado para colores planos con legibilidad sobre gameplay dinámico. Como referencia heurística, contrastes WCAG 2.x de 4.5:1 para texto normal, 3:1 para texto grande y gráficos/componentes esenciales pueden servir para evaluar pares de colores; no afirmar cumplimiento de norma de videojuegos ni aplicar tamaño web en px directamente al motor. Confirmar definiciones, versión y exigencias del proyecto cuando se citen estándares. Probar fondos extremos; usar placa, sombra controlada o contorno cuando sea necesario y redundancia de forma/icono/texto. 
   
Atender baja visión, daltonismo, motricidad, procesamiento, audición y sensibilidad al movimiento. Incluir tamaño/escala de interfaz, texto de subtítulos, fondo/opacidad, identificar hablante, permitir lectura/avance, alternativas a señales sonoras y hápticas, remap, hold/toggle, evitar pulsaciones repetitivas obligatorias cuando sea posible. Reducir movimiento o destellos; no usar efectos peligrosos para enfatizar instrucciones. Considerar asistencia/narración lectora si la plataforma/motor la soporta, con etiquetas/orden/valores; no prometer ese soporte sin comprobar.

## Resolución
Registrar resolución lógica (canvas), viewport real, ratio, scale policy, safe area en píxeles lógicos y unidades reales. Definir anclas, pivotes, márgenes y comportamiento expand/reflow/wrap/scroll/hide contextual. No estirar texto/iconos de forma no uniforme; no resolver todo encogiendo. Prueba mínima: tamaño menor soportado, diseño, uno más ancho, uno diferente de ratio y escalado de UI. Usar 16:9/16:10/21:9, 4:3 o portrait SOLO si soportados o útiles como pruebas exploratorias. Garantizar que hit-tests y render usan la misma transformación; comprobar letterbox y coordenadas.
   
Pixel art: definir base lógica entera, pixel snapping, filtro nearest para sprites pixelados, integer upscale si corresponde; decidir letterbox y espacio extra cuando ratio no coincide; fuentes raster a tamaños apropiados o usar fuentes legibles no pixeladas coherentes. No asumir que todo texto debe ser 8-bit. Evitar downscale y blur en assets críticos, revisar detalle y baseline.

## Plataforma
- PC: pruebas con teclado/mouse y mando si soportado, cambios de ventana/dpi/high-DPI, resize y múltiples aspect ratios.
- Consola/TV: legibilidad a distancia, safe area configurable si procede, foco explícito, retorno consistente.
- Móvil: orientación soportada, cutouts/barras, teclado virtual, touch, gesto, dedo no ocluye etiqueta; target físico cómodo verificado en dispositivo (tamaños en dp/pt o mm según plataforma, no px fijos).
- Handheld: pantalla pequeña, controles físicos, peso de texturas, suspend/resume cuando aplica.
- VR: confirmar soporte, validar en dispositivo la distancia, el campo visual, la comodidad y métodos de entrada; una imagen 2D no prueba usabilidad VR.

## Localización
Separar strings de código y arte (incluidos prompts y números). Usar parámetros y pluralización; reservar expansión verificando traducciones reales o pseudolocalización, no asumir una expansión exacta. Comprobar glyph coverage, font fallback, diacríticos, CJK, RTL y mirroring cuando se soporte; evitar concatenar frases. Probar valores mínimo/máximo, signos, decimales y unidades. Conservar acción/semántica aunque cambie icono o texto. Registrar decisiones si se limita soporte.
