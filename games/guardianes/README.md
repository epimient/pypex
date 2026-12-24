# Guardianes del Reino Antiguo

Juego de ejemplo de combate por turnos (desde 0.15), escrito con clases para
enseñar programación orientada a objetos. Dos bandos de tres guardianes (una
Guerrera, un Mago y una Arquera) se turnan; gana quien deja al otro sin nadie en
pie. Se juega contra la máquina o entre dos en el mismo PC.

```bash
pypex run games/guardianes
```

Para construirlo paso a paso mientras aprendes clases, herencia y
polimorfismo, sigue el [tutorial de Guardianes](../../docs/tutorial/guardianes.md).
El [documento de diseño](DISENO.md) explica las reglas y cómo está hecho con
clases, con su diagrama.

| Acción | Teclado | Mando |
| --- | --- | --- |
| Moverse por las opciones | flechas o `W` `A` `S` `D` | cruceta |
| Aceptar | `Enter` o `Espacio` | `A` |
| Volver un paso en el menú del turno | `Retroceso` (o `Esc`) | `B` |
| Pausa | `Esc` al elegir personaje, o durante la animación | `Start` |
| Pantalla completa | `F11` | — |
| Salir | «Salir» en la portada, `Esc` en la portada o cerrar la ventana | — |

Con dos jugadores, el teclado sirve al bando que tiene el turno. Con dos mandos,
el primero lleva a Luz y el segundo a Sombra; con uno solo, sirve a quien juega.

## El turno

En tu turno haces **una acción con uno de tus guardianes**, en tres pasos:

1. **Quién actúa.** No puede ser el mismo del turno anterior, salvo que sea el
   único que queda en pie: se ve más oscuro.
2. **Qué hace:** atacar, usar su habilidad o defenderse (recibe la mitad de daño
   hasta tu próximo turno).
3. **A quién**, si hace falta. Encima de cada objetivo aparece el daño que le
   harías, y «KO» si lo derribarías.

## Guardianes

| | Vida | Ataque | Defensa | Al atacar | Habilidad (espera 2 turnos) |
| --- | ---: | ---: | ---: | --- | --- |
| **Guerrera** | 100 | 28 | 22 | 20 % más de daño | **Guardia:** hasta tu próximo turno, el rival solo puede atacarla a ella. |
| **Mago** | 70 | 22 | 8 | Ignora la defensa | **Tormenta:** daña a todos los enemigos con la mitad de su ataque. |
| **Arquera** | 80 | 20 | 12 | Doble daño si su ataque supera la defensa del objetivo | **Flecha certera:** ataca y baja 10 la defensa del objetivo para todo el combate. |

El daño de un ataque normal es el ataque menos la defensa del objetivo, como
mínimo 5. El reloj junto a la barra de vida cuenta los turnos que faltan para
volver a usar la habilidad.

## Los archivos

| Archivo | Qué es | Usa PyPex |
| --- | --- | --- |
| `personajes.py` | `Personaje` (abstracta), `Guerrera`, `Mago`, `Arquera` y `Golpe` | No |
| `combate.py` | `Accion`, `Equipo` y `Combate`: las reglas del turno | No |
| `jugadores.py` | `Jugador`, `Humano` (el menú) y `Maquina` | No |
| `escenas.py` | `Portada`, `EscenaCombate`, `Pausa` y `Resultado` | Sí |
| `main.py` | `load()` y `px.run(...)` | Sí |
| `assets/hacer_arte.py` | Dibuja los guardianes ([detalles](assets/README.md)) | Solo pygame |
| `sounds/hacer_sonidos.py` | Genera los efectos ([detalles](sounds/README.md)) | No |

Las reglas se prueban sin abrir ninguna ventana: `tests/test_guardianes.py`.
