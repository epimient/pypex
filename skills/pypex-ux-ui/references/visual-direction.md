# Dirección artística de interfaces

## Investigación visual
Leer la identidad existente antes de fijar un estilo. Establecer adjetivos concretos (material, forma, luz, densidad, época, tipo de contraste, energía). Analizar capturas de gameplay y assets propios. Si se necesitan referencias externas y herramientas permiten buscar, usar fuentes atribuibles y distinguir referencia de asset reutilizable. Por referencia anotar origen/URL, pantalla/contexto, qué ayuda, qué falla, principio abstracto reutilizable y adaptación original. No calcar composiciones específicas, logotipos, tipografías propietarias incrustadas, iconos, ornamentación o arte de otro juego; generar un lenguaje propio, con prototipos suficientemente diferenciados. Si no hay acceso, trabajar desde descripciones sin fingir haber visto capturas.

## Matriz visual
| Estética | Recursos a explorar | Cuidado |
|---|---|---|
| Pixel art/retro | escala lógica, bordes enteros, paleta controlada, siluetas nítidas | fuente decorativa ilegible y subpíxeles |
| Oscura/gótica | materiales envejecidos, contraste controlado, siluetas, jerarquía ritual | grises sobre negro y ornamento invasivo |
| Fantasía artesanal | grabado, papel/metal/madera, motivos propios | la textura nunca tapa datos |
| Sci-fi/industrial | sistemas de señalización funcional, bloques, tipografía técnica | convertir toda pantalla en luces neón ilegibles |
| Horror | espacio negativo, ritmos lentos, contraste puntual | no esconder controles críticos para ambientar |
| Minimalista | proporción, consistencia de espaciado, contraste | minimalismo que elimina affordance |
| Cómic o ilustrado | ritmo, formas y tratamiento original de rótulos | arte compitiendo con selección/lectura |

Definir vocabulario de formas, ángulos, divisores, textura, contornos, sombras, opacidad y densidad. Usar materiales para transmitir función: superficie estable para información, acento para selección, contorno para focus. 
   
## Color y tipografía
Definir paleta semántica (bg/surface/text.primary/text.secondary/accent/focus/danger/warning/success/disabled), con estados sobre fondo concreto y alternativas no cromáticas. Registrar HEX/RGBA y uso, no solo muestras. Evaluar claridad en escala de grises y escenas con luces/daño/efectos. No asumir rojo/verde universales; coherencia interna y etiqueta adicional.

Definir familia de display para títulos y familia de lectura para textos; revisar licencias, disponibilidad, fallback, caracteres, numerales tabulares para datos que cambian, peso, leading, alineación, mínimos a resolución lógica y a tamaño físico. Probar etiquetas largas y texto de subtítulos; si un título decorativo se hace ilegible simplificarlo. Mantener jerarquía de 3–5 roles tipográficos, adaptables; no fijar un tamaño universal.

## Iconos y composición
Diseñar grid, tamaño lógico y padding, familia de siluetas/grosor, peso óptico, estado activo/deshabilitado y contraste. Una idea por icono; acompañar etiquetas para significados ambiguos; verificar tamaño real y navegación por mando. Para assets propios, distinguir concepto del archivo exportado. 
   
Usar alineación, baseline, proporción, ritmo de espacios, foco visual y agrupación por tarea. Dibujar sobre captura con zona del mundo protegida. No centrar todos los datos por estética. Si todo tiene un marco luminoso, nada destaca. Componer los elementos accesibles, no añadir badges y etiquetas redundantes.
