# PyPex — Sistema de identidad visual y diseño

**Versión:** 1.0 · **Fecha:** 15 de diciembre de 2026  
**Producto:** PyPex, motor de videojuegos 2D para Python  
**Concepto visual:** Retro-Industrial Cyberpunk / Pixel Terminal  
**Estado:** propuesta de identidad y especificación inicial para el proyecto

> **Reality is programmable.**  
> La realidad es programable.

---

## 1. Propósito del documento

Este documento establece cómo debe verse, sentirse y comunicarse PyPex. Es una referencia para diseñadores, desarrolladores y colaboradores que creen el sitio web, la documentación, los comandos de terminal, las herramientas de desarrollo, las presentaciones del motor o sus materiales de difusión.

El logotipo vectorial `PYPEX_logo.svg` y su degradado son la base visual ya desarrollada. El resto del sistema —colores funcionales, tipografías complementarias, normas para componentes y aplicaciones— constituye una propuesta de extensión coherente de esa identidad. El eslogan también se propone como punto de partida, no como un texto obligatorio para cada interfaz.

El sistema debe facilitar la creación de productos consistentes sin imponer restricciones estéticas a los videojuegos que se desarrollen con PyPex. Un juego puede tener cualquier estilo visual: la marca pertenece al motor, no a los juegos que lo usan.

## 2. Identidad de marca

### 2.1. Nombre y esencia

- **Nombre escrito:** PyPex.
- **Nombre en el logotipo:** PYPEX.
- **Nombre técnico:** `pypex` (cuando corresponda a un paquete, importación, identificador o ruta).
- **Descriptor recomendado:** Python 2D Game Engine.
- **Eslogan propuesto:** Reality is programmable.

La marca representa la capacidad de construir mundos, sistemas y experiencias interactivas mediante código. Debe transmitir que el desarrollo de videojuegos puede ser creativo, accesible y técnicamente riguroso, sin ocultar cómo funciona la tecnología.

### 2.2. Personalidad

| Atributo | Traducción al diseño |
|---|---|
| Técnica | Interfaces precisas, terminología clara, código legible y estados explícitos. |
| Creativa | Color expresivo, cultura pixel art y libertad para explorar proyectos. |
| Accesible | Documentación comprensible, jerarquías sencillas y ejemplos reproducibles. |
| Retro | Geometría de píxeles, caracteres monoespaciados y estética de terminal. |
| Futurista | Degradados de luz fría, paneles oscuros y sensación de profundidad digital. |
| Abierta | Apariencia de herramienta para creadores y desarrolladores, no de caja negra. |
| Directa | Menos adornos, más información útil; cada elemento tiene una función. |

### 2.3. Filosofía: retrofuturismo industrial

PyPex debe sentirse como una herramienta de desarrollo recuperada de una terminal de otra época, pero diseñada con los estándares de usabilidad actuales.

La dirección visual combina:

1. **Terminales informáticas de los años ochenta:** fondos oscuros, tipografía monoespaciada, información organizada mediante líneas, caracteres y bloques.
2. **Pixel art y ordenadores de 8/16 bits:** formas escalonadas, bordes rectos, geometría modular y economía de detalles.
3. **Demoscene y cultura informática:** experimentación gráfica, identidad basada en texto y uso expresivo del color.
4. **Interfaces industriales de ciencia ficción japonesa:** paneles de diagnóstico, jerarquías funcionales y señalización técnica; referencias de atmósfera, no reproducción de una interfaz o propiedad visual existente.
5. **Diseño de software contemporáneo:** legibilidad, accesibilidad, claridad, organización visual y estados consistentes.

La estética toma inspiración de terminales históricas, la ciencia ficción y el diseño pixelado; sin embargo, su identidad es propia. El degradado cian–azul–violeta diferencia a PyPex del habitual terminal monocromático verde o ámbar.

### 2.4. Principios innegociables

- **Función antes que decoración:** el diseño ayuda a programar, aprender y comprender.
- **Píxel antes que ornamento:** geometría escalonada y rectilínea, no ilustraciones arbitrarias.
- **Contraste antes que brillo:** usar luz fría de forma controlada; evitar resplandores que dificulten la lectura.
- **Retro en la apariencia, moderno en el uso:** no sacrificar accesibilidad por nostalgia.
- **Identidad consistente, no repetitiva:** el logotipo y el degradado no necesitan aparecer en todos los componentes.
- **El código es protagonista:** la documentación y las interfaces no deben competir visualmente con los ejemplos de programación.
- **Sin nostalgia impostada:** evitar etiquetas decorativas, falsos indicadores, ruido digital excesivo y mensajes de sistema que no aporten información real.

## 3. Logotipo

### 3.1. Construcción

El logotipo principal es un **wordmark tipográfico personalizado**, construido en vectores a partir de letras de bloque pixeladas.

No es una fuente convencional ni una imagen rasterizada. Su aspecto evoca texto ASCII ampliado y tipografía bitmap, pero se representa mediante trazados SVG.

Características:

- Cinco letras en mayúsculas: **PYPEX**.
- Siluetas gruesas y escalonadas, con ángulos rectos.
- Dos contornos finos desplazados hacia abajo y la derecha.
- Degradado vertical de blanco hielo a cian, azul y violeta.
- Fondo transparente en el archivo maestro.
- Composición panorámica, relación del lienzo 3:1.
- El SVG maestro tiene un `viewBox` de `0 0 2172 724`.

El doble desplazamiento sugiere profundidad digital sin recurrir a una extrusión tridimensional, sombras difusas o efectos de iluminación realista.

### 3.2. Archivo maestro

```text
PYPEX_logo.svg
```

El logotipo debe mantenerse como arte vectorial independiente de los textos de interfaz. No se debe intentar reconstruir escribiendo PYPEX con una fuente parecida.

El SVG permite editar los trazados, el degradado y los contornos sin perder calidad al escalar.

### 3.3. Versiones de uso

| Variante | Aplicación | Estado |
|---|---|---|
| Principal a color | Portada web, README, presentación, pantalla inicial | Disponible en SVG |
| Monocromática clara | Grabado, impresión monocroma, fondos oscuros | Propuesta |
| Monocromática oscura | Fondos claros, impresión en papel | Propuesta |
| Simplificada | Tamaños pequeños donde el doble contorno pierde legibilidad | Propuesta |
| Isotipo compacto | Favicon, icono de aplicación, avatar | Propuesta |
| Banner de caracteres | Consolas sin soporte de imágenes | Ejemplo en la sección 10 |

Las variantes propuestas deben derivar de las formas originales; no se consideran recursos gráficos ya entregados.

Para el isotipo compacto se recomienda explorar una **P** o una combinación **PX** que conserve los escalones del logotipo. Su diseño definitivo se aprobará antes de aplicarlo a iconos de distribución.

### 3.4. Área de seguridad y tamaños

- Reservar un espacio libre alrededor de la silueta equivalente a aproximadamente **una cuarta parte de la altura del cuerpo de las letras**.
- Mantener la proporción del archivo original; nunca estirar horizontal o verticalmente.
- Para el wordmark completo con los dos contornos, comenzar con un mínimo recomendado de **240 px de ancho** en pantalla.
- Por debajo de ese tamaño, verificar la separación de contornos y usar una versión simplificada si se requiere.
- Para iconos de 16–64 px, utilizar el futuro isotipo compacto, no reducir el wordmark completo.

Estos mínimos son objetivos iniciales de implementación. Deben validarse visualmente en cada soporte y resolución.

### 3.5. Usos incorrectos

- Cambiar el orden, espaciado o proporciones de las letras.
- Rotar el logotipo o inclinarlo arbitrariamente.
- Cambiar el degradado a una orientación horizontal sin una variante aprobada.
- Sustituir las letras originales por una fuente genérica.
- Añadir un tercer contorno, biseles, reflejos, brillos o sombras intensas.
- Colocar el logotipo completo sobre una fotografía con poco contraste.
- Introducir mascotas, joysticks, mandos, dragones o iconos genéricos dentro del wordmark.
- Imprimir o aplicar el logotipo a un fondo claro sin comprobar su contraste.

## 4. Paleta cromática

### 4.1. Colores de identidad

Los cinco colores del degradado corresponden a los valores presentes en el SVG maestro. El fondo recomendado reproduce el aspecto oscuro de la propuesta de marca, aunque no está pintado dentro del SVG.

| Nombre | HEX | RGB | Función |
|---|---|---|---|
| Ice White | `#E4FAFF` | 228, 250, 255 | Inicio del degradado y resaltado luminoso. |
| Cyber Cyan | `#7BDDF4` | 123, 221, 244 | Color primario visible, foco y enlaces. |
| Signal Blue | `#59B9E9` | 89, 185, 233 | Transición del degradado y datos gráficos. |
| Electric Blue | `#6193E1` | 97, 147, 225 | Acciones, información y profundidad cromática. |
| Retro Violet | `#8A4EBA` | 138, 78, 186 | Base del degradado, decoración y acento de marca. |
| Terminal Dark | `#191B26` | 25, 27, 38 | Fondo principal de marca. |

**Cyber Cyan** es el acento funcional dominante del producto. El violeta debe servir principalmente para completar la identidad y aportar profundidad, no como color de texto pequeño.

El degradado distintivo está inspirado en la estética de luz digital fría y pantallas retro. Es el elemento cromático más reconocible de PyPex.

### 4.2. Degradado oficial del logotipo

| Posición vertical | Color |
|---:|---|
| 0 % | Ice White — `#E4FAFF` |
| 30 % | Cyber Cyan — `#7BDDF4` |
| 54 % | Signal Blue — `#59B9E9` |
| 77 % | Electric Blue — `#6193E1` |
| 100 % | Retro Violet — `#8A4EBA` |

```css
background: linear-gradient(
  180deg,
  #E4FAFF 0%,
  #7BDDF4 30%,
  #59B9E9 54%,
  #6193E1 77%,
  #8A4EBA 100%
);
```

La dirección siempre va del blanco hielo superior al violeta inferior. En el SVG, el degradado se aplica tanto a las letras como a sus contornos.

### 4.3. Colores de superficies y texto

Paleta funcional propuesta para interfaces, documentación, páginas del proyecto y herramientas de desarrollo.

| Token | HEX | Uso |
|---|---|---|
| `bg-deep` | `#0E1018` | Fondo profundo, terminal y áreas de concentración. |
| `bg-base` | `#191B26` | Fondo general y color de marca oscuro. |
| `surface-1` | `#242838` | Paneles, tarjetas y barras laterales. |
| `surface-2` | `#2E3448` | Superficies elevadas y hover. |
| `surface-3` | `#373E56` | Selección y contenedores destacados, con texto contrastado. |
| `border-subtle` | `#3A4055` | Separadores decorativos de bajo énfasis. |
| `border-control` | `#8792AF` | Bordes visibles de controles y áreas interactivas. |
| `text-primary` | `#E7EAF3` | Texto principal y etiquetas. |
| `text-secondary` | `#A6B0C8` | Descripciones, metadatos y ayudas. |
| `text-muted` | `#8792AF` | Texto auxiliar sobre fondos contrastados. |
| `text-on-accent` | `#0E1018` | Texto oscuro sobre acciones claras o cian. |
| `white` | `#FFFFFF` | Fondos claros e impresión, cuando se requiera. |

Los bordes decorativos de bajo contraste **no** deben utilizarse como único indicador del límite de un control interactivo.

### 4.4. Colores funcionales y semánticos

Los colores de estado no pertenecen al degradado principal. Se incorporan para transmitir información y favorecer la operación del software.

| Estado | HEX | Uso |
|---|---|---|
| Éxito / operativo | `#6EE7A8` | Inicio correcto, pruebas aprobadas, operaciones completadas. |
| Información | `#8ACBFF` | Mensajes informativos, ayuda y notificaciones. |
| Advertencia | `#F9C86B` | Riesgos, configuraciones incompletas, deprecaciones. |
| Error / crítico | `#FF7894` | Fallos, test fallidos y errores recuperables o críticos. |
| Selección / experimental | `#C0A4FF` | Funciones experimentales, etiquetas o preferencias seleccionadas. |
| Neutral | `#A6B0C8` | Inactividad, metadatos y estados no prioritarios. |

No usar el verde para toda la estética de terminal ni el rojo para decoración. Los mensajes importantes deben combinar color, texto y, cuando sea útil, un icono.

Ejemplos:

```text
[OK]   Operación completada
[INFO] Nuevo proyecto disponible
[WARN] Configuración incompleta
[ERR]  No se pudo cargar el recurso
```

### 4.5. Colores para resaltado de código

| Elemento | Color |
|---|---|
| Texto / variable | `#E7EAF3` |
| Comentario | `#8792AF` |
| Palabra reservada | `#C0A4FF` |
| Cadena de texto | `#6EE7A8` |
| Número / constante | `#F9C86B` |
| Función / método | `#7BDDF4` |
| Clase / tipo | `#8ACBFF` |
| Operador / puntuación | `#A6B0C8` |
| Error de sintaxis o diagnóstico | `#FF7894` |

Fondo recomendado: `#0E1018`. El resaltado debe apoyarse también en la estructura del código y no cambiar los caracteres ni su legibilidad.

### 4.6. Proporciones y combinaciones

Como guía orientativa para la composición de interfaces:

- **70 %:** fondos y superficies oscuros.
- **20 %:** texto, bordes y elementos neutrales.
- **10 %:** acentos, degradados y colores de estado.

No es una regla matemática. Una portada puede otorgar mayor protagonismo al degradado, mientras que una tabla de documentación puede necesitar prácticamente solo texto y colores neutrales.

Combinación principal: fondo Terminal Dark + texto primario + Cyber Cyan.  
Combinación secundaria: superficie elevada + Electric Blue + acento violeta claro.

## 5. Tipografía

### 5.1. Sistema tipográfico

| Rol | Familia propuesta | Alternativa |
|---|---|---|
| Logotipo | Trazado vectorial personalizado | No sustituir por una fuente |
| Titulares expresivos | VT323 | Una fuente pixelada equivalente aprobada |
| Interfaz y navegación técnica | IBM Plex Mono | JetBrains Mono, monospace |
| Código y terminal | IBM Plex Mono | JetBrains Mono, Consolas, monospace |
| Lectura extensa en documentación | IBM Plex Sans | system-ui, sans-serif |

La tipografía pixelada se reserva para titulares breves, pantallas de introducción y piezas promocionales. No se emplea para párrafos largos, mensajes de error complejos ni código.

La combinación Mono + Sans preserva el carácter técnico sin que la documentación se convierta en una terminal ilegible de 1983.

Antes de redistribuir cualquier fuente, se deben comprobar la licencia específica de la versión seleccionada y sus condiciones de redistribución. Los nombres de esta tabla son recomendaciones, no una declaración de licencias.

### 5.2. Escala tipográfica

| Nivel | Tamaño orientativo | Interlineado | Uso |
|---|---:|---:|---|
| Display | 48–64 px | 1.05–1.15 | Portadas o titulares breves. |
| H1 | 36 px | 1.2 | Título de página. |
| H2 | 26 px | 1.3 | Secciones. |
| H3 | 20 px | 1.4 | Subsecciones y paneles. |
| Body | 16 px | 1.6 | Texto de lectura. |
| UI | 14–16 px | 1.4–1.5 | Controles y navegación. |
| Code | 14–16 px | 1.6 | Bloques de código. |
| Caption | 12–13 px | 1.5 | Metadatos secundarios. |

Ajustar mediante unidades escalables cuando sea posible y permitir el zoom sin recortar contenido. Usar pesos 400, 500 y 600 como base. No convertir todos los encabezados a mayúsculas: reservarlas para el logotipo, etiquetas cortas y el lenguaje propio de consola.

## 6. Lenguaje visual y geometría

### 6.1. Cuadrícula

La identidad utiliza una estructura modular basada en múltiplos de 4 px y una rejilla principal de 8 px.

| Token de espacio | Valor |
|---|---:|
| `space-1` | 4 px |
| `space-2` | 8 px |
| `space-3` | 12 px |
| `space-4` | 16 px |
| `space-5` | 24 px |
| `space-6` | 32 px |
| `space-7` | 48 px |
| `space-8` | 64 px |

Alinear texto, paneles, iconos, botones y bloques de código. Priorizar márgenes generosos frente a una apariencia saturada.

### 6.2. Esquinas y líneas

- Rectángulos y geometrías rectilíneas como forma predominante.
- Esquinas: 0–4 px en componentes; hasta 6 px en paneles amplios si mejora la agrupación.
- Bordes: 1 px en divisores, 2 px en foco y señalización especial.
- Evitar esquinas excesivamente redondeadas, tarjetas tipo cápsula y sombras blandas en toda la interfaz.
- El doble contorno se reserva para el logotipo y algunos elementos gráficos cuidadosamente seleccionados.

### 6.3. Texturas

Se permiten líneas CRT muy sutiles, tramas geométricas y retículas ocasionales en fondos promocionales, portadas y splash screens. Mantener una opacidad aproximada de 2–5 % y comprobar la legibilidad.

No aplicar scanlines sobre texto, código, iconos, tablas o formularios. Evitar distorsión cromática permanente, ruido animado y glitches que cambien la forma o el significado de la información.

### 6.4. Iconografía

- Dibujos geométricos de formas simples, preferiblemente sobre cuadrícula de 24 px.
- Una familia de iconos consistente en la interfaz.
- Trazo de alrededor de 1.5–2 px, según tamaño.
- Usar iconos acompañados de texto cuando su función no sea evidente.
- Los iconos pixel art pueden aparecer en ilustraciones y materiales de marca, sin obligar a que todos los iconos de interfaz sean pixelados.
- Si un icono es relevante para la operación, debe resultar comprensible incluso sin color.

## 7. Componentes de interfaz

Estas especificaciones se aplican al futuro software de PyPex, sus herramientas web y sus páginas de documentación. No presuponen que exista un editor gráfico ni obliga a implementarlo.

### 7.1. Botones

| Variante | Fondo | Texto | Comportamiento |
|---|---|---|---|
| Primario | `#7BDDF4` | `#0E1018` | Una acción principal por grupo lógico. Hover más claro: `#E4FAFF`. |
| Secundario | `#242838` | `#E7EAF3` | Borde `#8792AF`. Hover `#2E3448`. |
| Terciario | Transparente | `#7BDDF4` | Enlaces o acciones de baja prioridad. |
| Destructivo | `#FF7894` | `#0E1018` | Solo acciones realmente destructivas. Confirmar si existe riesgo irreversible. |

El foco de teclado debe ser visible, por ejemplo con un anillo cian de 2 px separado del control. Los controles de estado deshabilitado deben conservar legibilidad y estar claramente identificados. No confiar solo en cambios de color.

### 7.2. Paneles y tarjetas

- Fondo: `surface-1`.
- Borde: `border-subtle` si es puramente decorativo.
- Espacio interior: 16–24 px.
- Títulos breves, preferiblemente asociados a funciones.
- Evitar tarjetas anidadas sin necesidad y bordes triples decorativos.

### 7.3. Formularios

- Etiqueta visible sobre el campo.
- Fondo `bg-deep` o `surface-1`.
- Borde perceptible `border-control`.
- Foco cian, sin animaciones agresivas.
- Errores mediante mensaje legible y color semántico; no solo un borde rojo.
- Texto auxiliar debajo del control cuando sea necesario.

### 7.4. Navegación

Las secciones activas utilizan una indicación cian y una marca visible adicional, por ejemplo un borde lateral. El texto conserva la legibilidad. Evitar usar el degradado para todas las secciones.

### 7.5. Indicadores y estados

El usuario no necesita ver un supuesto contador de subsistemas activos si no existe realmente. Mostrar información medible y útil: nombre, estado, versión, progreso real, errores y acciones de recuperación.

Las barras de progreso utilizan cian o azul sobre superficie oscura. Mostrar porcentaje cuando el progreso sea determinable; si es indeterminado, indicarlo como tal.

### 7.6. Gráficos y datos

- Priorizar cian y azul para la serie principal.
- Utilizar violeta claro, verde, ámbar y rosa para series adicionales, distinguiéndolas también mediante etiquetas o patrones.
- Usar ejes, unidades y leyendas legibles.
- Evitar barras con degradados que dificulten comparar magnitudes.
- No generar paneles de monitoreo con información inventada para aparentar complejidad.

## 8. Movimiento e interacción

La animación evoca una terminal que se encuentra activa, no una interfaz que está fallando.

| Interacción | Duración orientativa |
|---|---:|
| Hover y cambios de foco | 100–150 ms |
| Entrada de panel o transición corta | 150–220 ms |
| Aparición de contenido relevante | 200–300 ms |
| Presentación inicial del logotipo | 400–800 ms, opcional |

Posibles recursos de marca:

- Escaneo vertical tenue que atraviesa el logotipo.
- Cursor monoespaciado parpadeante durante una animación inicial.
- Aparición secuencial de líneas de estado reales.
- Revelado de un contorno en el splash screen.

Evitar parpadeos rápidos, estrobos, desplazamientos repetitivos y animaciones que bloqueen la interacción. Respetar la preferencia de movimiento reducido y permitir omitir los efectos de arranque. Nunca simular que el producto tarda en iniciar cuando ya está disponible.

## 9. Tono de comunicación

PyPex habla como una herramienta de desarrollo amigable, precisa y directa.

**Sí:**

- Explicar al usuario qué sucedió y cómo resolverlo.
- Mantener mensajes cortos, claros y útiles.
- Diferenciar advertencias de errores.
- Utilizar los términos técnicos cuando aporten precisión.
- Reservar el tono retro para el estilo, no para obstaculizar la comprensión.

**No:**

- Mensajes crípticos como `FATAL SYSTEM FAILURE` sin contexto.
- Simular mensajes de acceso clasificado o sistemas no existentes.
- Usar frases grandilocuentes, relleno o etiquetas innecesarias.
- Sobrecargar los textos con palabras como *cyber*, *matrix* o *protocol*.

Ejemplo:

```text
[ERR] No se pudo cargar assets/player.png.
      Comprueba que el archivo existe y que la ruta es correcta.
```

## 10. Aplicaciones de la marca

### 10.1. Terminal y CLI

La experiencia en terminal es una aplicación central de la identidad. El logotipo SVG no puede mostrarse en una terminal de texto convencional, por lo que se propone un banner de caracteres ASCII o Unicode como alternativa.

El siguiente banner utiliza únicamente caracteres ASCII imprimibles:

```text
##### #   # ##### ##### #   #
#   # #   # #   # #      # #
#####  # #  ##### ####    #
#       #   #     #      # #
#       #   #     ##### #   #

Python 2D Game Engine
```

No es una copia exacta del SVG y debe tratarse como una variante textual. En espacios reducidos se puede usar:

```text
PYPEX >_
```

Guías para implementaciones:

- Detectar si el entorno admite color antes de emitir secuencias ANSI.
- Si soporta RGB de 24 bits, aproximar el degradado por filas de texto o caracteres.
- En terminales básicas usar una salida monocromática legible.
- Respetar preferencias de desactivación de color, por ejemplo `NO_COLOR`.
- No introducir colores o banners en una salida que se destine a scripts; ofrecer salida sin decoración cuando aplique.
- No limpiar automáticamente el historial de terminal solo como efecto visual.
- No asumir que la CLI o un comando de PyPex concreto ya existe por el hecho de aparecer en esta guía.

### 10.2. Sitio web

Dirección propuesta:

- Fondo Terminal Dark.
- Logotipo en SVG, protagonista de la portada.
- Descriptor claro: Python 2D Game Engine.
- Documentación y ejemplos de código como acciones principales.
- Navegación monoespaciada y jerarquía simple.
- Bloques de código con sintaxis resaltada y copia fácil.
- Paneles oscuros sin exceso de tarjetas ni efectos brillantes.
- Uso moderado de ilustraciones pixel art originales para explicar conceptos del motor.

La página debe presentar información de producto verificable; solo mostrar funciones, comandos y ejemplos que realmente pertenezcan a la versión correspondiente.

### 10.3. Documentación y README

- Encabezado con el logotipo y una descripción funcional.
- Texto de lectura legible tanto en modo oscuro como en modo claro.
- Código y terminal en un estilo coherente con la paleta técnica.
- Estructura de navegación y encabezados clara.
- Compatibilidad con lectores de pantalla mediante texto alternativo del logotipo.
- Si el README se renderiza en fondos claros y oscuros, elegir una variante contrastada en cada tema o colocar el logo sobre una superficie oscura definida.

Ejemplo conceptual de integración cuando el archivo esté junto al README:

```html
<p align="center">
  <img src="./PYPEX_logo.svg" width="600" alt="PyPex">
</p>
<p align="center">Python 2D Game Engine</p>
```

El atributo `src` debe ajustarse a la ruta real del recurso en el repositorio. Dependiendo del renderizador de Markdown, no se debe confiar en estilos CSS embebidos.

### 10.4. Splash screen

- Fondo: `#191B26`.
- Logotipo centrado, con espacio libre a su alrededor.
- Mostrar la versión solo si es real y útil.
- Mostrar estados de inicialización solamente cuando correspondan a operaciones reales.
- El cierre o transición debe depender de que el motor esté listo, no de la duración de la animación.
- No imponer la pantalla introductoria a los juegos creados con PyPex.

### 10.5. Herramientas, editor y depuración

Si se construyen herramientas gráficas, la apariencia deberá priorizar los datos, archivos, escenas, recursos o estados reales. Utilizar la misma paleta, componentes y escala.

El contenido del juego —por ejemplo una escena o sprite— debe mostrarse sin filtros de marca que alteren sus colores. Los contornos de herramientas y de selección se pueden colorear con cian.

### 10.6. Presentaciones, redes y material promocional

- Fondo oscuro y logotipo de alto contraste, preferiblemente a gran tamaño.
- Una idea principal por composición.
- Pixel art original cuando explique una característica o un proyecto.
- Degradado en titulares breves o en elementos de énfasis, no en párrafos.
- Capturas de proyectos reales antes que imágenes de software genérico.
- No utilizar logos, personajes o interfaces de terceros como parte de la identidad de PyPex.

## 11. Accesibilidad

La apariencia retro no debe comprometer la comprensión ni el uso de la herramienta.

### 11.1. Contraste

Como objetivos de diseño, utilizar una relación mínima de contraste de 4.5:1 para texto corriente y de 3:1 para elementos grandes o gráficos funcionales, verificando cada combinación concreta y el contexto de uso.

Relaciones aproximadas calculadas mediante luminancia relativa sRGB, sobre el fondo principal `#191B26`:

| Color de primer plano | Relación aproximada |
|---|---:|
| Ice White `#E4FAFF` | 15.84:1 |
| Texto principal `#E7EAF3` | 14.24:1 |
| Cyber Cyan `#7BDDF4` | 11.00:1 |
| Texto secundario `#A6B0C8` | 7.88:1 |
| Signal Blue `#59B9E9` | 7.78:1 |
| Electric Blue `#6193E1` | 5.52:1 |
| Retro Violet `#8A4EBA` | 3.16:1 |
| Violeta funcional `#C0A4FF` | 8.15:1 |
| Error `#FF7894` | 6.82:1 |

El violeta original no debe emplearse como texto pequeño sobre Terminal Dark ni como borde funcional sobre Surface 1 (donde el contraste es todavía menor). El degradado del logo se reserva a logotipos y elementos expresivos.

No asumir que un color que funciona sobre el fondo principal funciona sobre todos los paneles. Por ejemplo, al usar Surface 2 o Surface 3 se debe volver a comprobar el contraste de texto secundario, controles y foco.

### 11.2. Requisitos prácticos

- Foco visible y recorrido lógico mediante teclado.
- Etiquetas descriptivas para iconos interactivos y formularios.
- Información importante comunicada mediante texto, no solo color.
- Adaptación al zoom y a pantallas pequeñas.
- Evitar fuentes pixeladas pequeñas, muy estrechas o con contadores poco claros.
- Evitar parpadeos y efectos molestos.
- Alternativas textuales para recursos gráficos informativos.
- No usar degradados en textos largos o elementos de diagnóstico.
- Ajustar la experiencia a las preferencias del usuario, especialmente color y movimiento.

Estas pautas no sustituyen las pruebas de accesibilidad ni certifican la conformidad de interfaces que aún no se han implementado.

## 12. Tokens de diseño para CSS

La siguiente referencia permite trasladar la identidad al frontend. Mantener un único origen para los tokens y evitar repetir códigos hexadecimales arbitrariamente en componentes.

```css
:root {
  /* Marca */
  --px-ice: #E4FAFF;
  --px-cyan: #7BDDF4;
  --px-signal-blue: #59B9E9;
  --px-electric-blue: #6193E1;
  --px-violet: #8A4EBA;

  --px-brand-gradient: linear-gradient(
    180deg,
    var(--px-ice) 0%,
    var(--px-cyan) 30%,
    var(--px-signal-blue) 54%,
    var(--px-electric-blue) 77%,
    var(--px-violet) 100%
  );

  /* Superficies */
  --px-bg-deep: #0E1018;
  --px-bg-base: #191B26;
  --px-surface-1: #242838;
  --px-surface-2: #2E3448;
  --px-surface-3: #373E56;

  /* Texto y bordes */
  --px-text-primary: #E7EAF3;
  --px-text-secondary: #A6B0C8;
  --px-text-muted: #8792AF;
  --px-text-on-accent: #0E1018;
  --px-border-subtle: #3A4055;
  --px-border-control: #8792AF;

  /* Semántica */
  --px-success: #6EE7A8;
  --px-info: #8ACBFF;
  --px-warning: #F9C86B;
  --px-error: #FF7894;
  --px-experimental: #C0A4FF;
  --px-neutral: #A6B0C8;

  /* Tipografía */
  --px-font-display: "VT323", "IBM Plex Mono", monospace;
  --px-font-mono: "IBM Plex Mono", "JetBrains Mono", Consolas, monospace;
  --px-font-body: "IBM Plex Sans", system-ui, sans-serif;

  /* Espaciado */
  --px-space-1: 0.25rem;
  --px-space-2: 0.5rem;
  --px-space-3: 0.75rem;
  --px-space-4: 1rem;
  --px-space-5: 1.5rem;
  --px-space-6: 2rem;
  --px-space-7: 3rem;
  --px-space-8: 4rem;

  /* Forma y movimiento */
  --px-radius-sm: 2px;
  --px-radius-md: 4px;
  --px-radius-lg: 6px;
  --px-border-width: 1px;
  --px-focus-width: 2px;
  --px-transition-fast: 120ms;
  --px-transition-normal: 200ms;
}

body {
  color-scheme: dark;
  background-color: var(--px-bg-base);
  color: var(--px-text-primary);
  font-family: var(--px-font-body);
  line-height: 1.6;
}

code, pre, .terminal, .technical-label {
  font-family: var(--px-font-mono);
}

pre {
  background: var(--px-bg-deep);
  border: var(--px-border-width) solid var(--px-border-subtle);
  border-radius: var(--px-radius-md);
  padding: var(--px-space-4);
  overflow-x: auto;
}

a {
  color: var(--px-cyan);
  text-decoration: underline;
  text-underline-offset: 0.2em;
}

.button-primary {
  background: var(--px-cyan);
  color: var(--px-text-on-accent);
  border: 1px solid transparent;
  border-radius: var(--px-radius-md);
  padding: var(--px-space-3) var(--px-space-4);
  font-family: var(--px-font-mono);
  font-weight: 600;
  transition: background-color var(--px-transition-fast);
}

.button-primary:hover:not(:disabled) {
  background: var(--px-ice);
}

.button-primary:disabled {
  background: var(--px-surface-3);
  color: var(--px-text-secondary);
  cursor: not-allowed;
}

:focus-visible {
  outline: var(--px-focus-width) solid var(--px-cyan);
  outline-offset: 3px;
}

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

Los ejemplos son una base de implementación, no una hoja de estilos completa ni una declaración de que los componentes ya existen.

## 13. Tokens de referencia para Python

Si futuras herramientas internas de PyPex necesitan la paleta, representar colores mediante constantes o un objeto de tema independiente de la lógica del motor.

```python
BRAND = {
    "ice": "#E4FAFF",
    "cyan": "#7BDDF4",
    "signal_blue": "#59B9E9",
    "electric_blue": "#6193E1",
    "violet": "#8A4EBA",
}

THEME = {
    "background_deep": "#0E1018",
    "background": "#191B26",
    "surface": "#242838",
    "surface_hover": "#2E3448",
    "surface_selected": "#373E56",
    "text": "#E7EAF3",
    "text_secondary": "#A6B0C8",
    "text_muted": "#8792AF",
    "text_on_accent": "#0E1018",
    "border": "#3A4055",
    "border_control": "#8792AF",
    "accent": BRAND["cyan"],
    "success": "#6EE7A8",
    "info": "#8ACBFF",
    "warning": "#F9C86B",
    "error": "#FF7894",
    "experimental": "#C0A4FF",
}

def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.removeprefix("#")
    if len(value) != 6:
        raise ValueError("Se requiere un color hexadecimal RRGGBB.")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))
```

Estas constantes son un ejemplo de diseño, no parte de la API oficial del motor. Evitar que la lógica de renderizado del juego dependa obligatoriamente de los colores de marca.

## 14. Organización de los recursos de marca

Estructura propuesta para el repositorio, adaptable a su organización efectiva:

```text
design.md
assets/
└── brand/
    ├── PYPEX_logo.svg
    ├── logo-monochrome-light.svg  # pendiente
    ├── logo-monochrome-dark.svg   # pendiente
    ├── logo-compact.svg            # pendiente
    ├── favicon.svg                 # pendiente
    ├── logo-og.png                 # pendiente
    ├── terminal-banner.txt        # pendiente
    └── tokens.css                 # pendiente
```

Conservar los archivos fuente vectoriales. Generar PNG solo para aplicaciones que lo requieran y mantener versiones derivadas de forma controlada. No sustituir el maestro por capturas de pantalla.

El logo y los recursos de marca deben tener su propia política de uso documentada. La definición legal de marca y su relación con la licencia del motor debe revisarse por separado; este documento no concede ni restringe permisos legales.

## 15. Lista de control

Antes de aprobar una nueva pieza, comprobar:

- [ ] El nombre se escribe PyPex, PYPEX o pypex según el contexto.
- [ ] Se utiliza el SVG maestro o una variante oficialmente aprobada.
- [ ] El logotipo no está deformado ni pierde los contornos por su tamaño.
- [ ] La composición emplea la paleta definida.
- [ ] Los estados funcionales utilizan colores semánticos coherentes.
- [ ] El texto y los controles tienen un contraste comprobado.
- [ ] El contenido sigue siendo comprensible sin color o animación.
- [ ] El diseño funciona con teclado cuando corresponde.
- [ ] Las texturas y efectos no interfieren con la lectura.
- [ ] La tipografía y el espaciado respetan la jerarquía.
- [ ] Las funcionalidades y datos representados son reales.
- [ ] La pieza no reproduce activos visuales propietarios de terceros.

## 16. Resumen de la dirección de arte

**PyPex es una herramienta de desarrollo con alma de terminal retro.**

Su firma visual es el wordmark pixelado con doble contorno desplazado y un degradado frío que desciende del blanco hielo al violeta. Sobre fondos oscuros, la interfaz utiliza cian como acento funcional, texto monoespaciado en contextos técnicos y una geometría industrial minimalista.

La marca no busca imitar un ordenador antiguo. Busca recuperar su lenguaje visual y reinterpretarlo con la precisión, legibilidad y accesibilidad de las herramientas de desarrollo modernas.

> **Retro en la forma. Moderno en la experiencia. Libre en la creación.**

