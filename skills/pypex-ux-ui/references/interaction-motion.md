# Interacción, input, motion y feedback

## Contrato por componente
Especificar default, hover (si hay puntero), focus (con teclado/mando, distinguible sin color solo), pressed, selected/checked, disabled (+ razón cuando relevante), loading, success, error, empty. Diferenciar focus de selected; pressed indica interacción; selected estado persistente. Para toggles registrar valor y estado pendiente. No depender de hover para información indispensable. 
   
Definir activación, cancelación, repeat/hold, captura, drag, scroll, shortcut, regreso, feedback, persistencia. Cuando existe botón "atrás", no disparar también una acción de gameplay con el mismo input. Debounce/repeat adecuado al dispositivo, no perder pulsaciones rápidas válidas; confirmar que focus se restituye al cerrar modal y que se captura solo la capa superior. Si un foco desaparece, elegir vecino lógico. Evitar focus traps no intencionales. En menús circulares probar límites y wrap; en grid definir grafo por dirección por cada control. Mostrar el device/glyph activo a partir de acciones mapeadas, no del keycode fijo; tolerar desconexión y drift, no alternar iconos ante ruido del stick.

| Entrada | Diseñar |
|---|---|
| Mouse | hover, hit-test, captura de drag, rueda, cancelación, alternativa a arrastrar |
| Teclado | foco visible, Enter/Espacio, volver coherente, atajos remapeables |
| Mando | orden direccional explícito, sin hover, prompts por acción, scroll al foco, cancelar |
| Touch | objetivo amplio según dispositivo, separación, dedo no tapa dato, no hover, orientación y safe areas |
| Otros/VR | señalar capacidades reales, puntero, alcance, distancia física, alternativas y comodidad |

## Feedback
Acción → señal inmediata de recepción → resultado autoritativo → recuperación si falla. Mensajes locales cerca del control, alertas globales solo si de alcance global. Multisensorial cuando disponible: visual, sonoro, háptico; los canales opcionales no pueden ser los únicos. Sonido coherente (foco vs activación vs error), no saturar al navegar. Haptics configurables y moderados según plataforma. Para daño, mostrar estado sin ocultar acción; no imponer sacudida/flash. Cooldown: tiempo restante, progreso visual y forma de estado listo. Un valor mostrado no debe discrepar del estado de juego.

## Motion
Documentar evento, elemento, propiedades animadas, tiempo, easing, dirección, prioridad, cancelación/interrupción, estado final, reduced motion. Puntos de partida ajustables (no requisitos): transición de foco 80–120 ms, apertura simple 150–250 ms, panel complejo 200–350 ms. Feedback crítico debe ser perceptible inmediatamente; animar refinamiento no recepción. Evitar bloquear interacción por adorno. Priorizar animaciones que explican transición espacial o causa-efecto. Al reabrir rápido/interrumpir cancelar tween anterior, no encadenar estados obsoletos. En reduced motion mantener cambio instantáneo o fade breve sin desplazamiento/flashes innecesarios. Evaluar animación real a fps objetivo y con entradas rápidas.
