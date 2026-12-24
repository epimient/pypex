"""Capturas de los juegos de ejemplo en plena partida, para la web.

Ejecuta cada juego sin pantalla, juega por la persona (teclas y clics
simulados como eventos de verdad) y guarda el último fotograma en web/img/.
Lo que los juegos guardan (ajustes, récords) va a una carpeta temporal.

    python web/capturas.py              # todos los juegos
    python web/capturas.py invaders     # solo uno
"""

import math
import os
import runpy
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
os.environ.setdefault("PYPEX_SAVE_DIR", tempfile.mkdtemp(prefix="pypex-capturas-"))

import pygame  # noqa: E402

import pypex as px  # noqa: E402
from pypex import core  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = Path(__file__).resolve().parent / "img"


def tecla(nombre):
    return [("tecla", nombre)]


def arrastre(x0, y0, x1, y1):
    """Pulsar en (x0, y0), arrastrar y soltar en (x1, y1), en dos fotogramas."""
    return [("mover", x0, y0), ("pulsar", x0, y0), ("mover", x1, y1), ("soltar", x1, y1)]


def clic(columna, fila, tile=32):
    return [("clic", columna * tile + tile // 2, fila * tile + tile // 2)]


# Juego -> (fotogramas, teclas y botones del ratón mantenidos según el fotograma, {fotograma: acciones})
GUIONES = {
    "invaders": (
        330,
        lambda f: {"space", "left"} if 120 < f < 200 else {"space"},
        {5: tecla("space")},
    ),
    "platformer": (
        96,
        lambda f: {"right"} if f > 10 else set(),
        {5: tecla("space"), 70: tecla("space")},
    ),
    "defense": (
        640,
        lambda f: set(),
        {
            5: [("clic", 320, 282)],
            20: clic(7, 3), 26: clic(12, 7), 32: clic(4, 6),
            40: tecla("space"),
        },
    ),
    # Derribo necesita pymunk: pip install "pypex-engine[physics]".
    "demolition": (
        108,
        lambda f: set(),
        {5: [("clic", 480, 300)], 40: arrastre(160, 380, 65, 435)},
    ),
    # Portada → 1 JUGADOR → elegir Tuerca; luego se acerca a la máquina y pega.
    "robots": (
        330,
        lambda f: {"d"} if 150 < f < 200 else set(),
        {5: tecla("return"), 10: tecla("return"), 15: tecla("return"),
         **{f: tecla("g") for f in range(200, 320, 14)}, 302: tecla("h")},
    ),
    # Primer circuito, gas a fondo: la primera duna, saltando con los rivales.
    "motocross": (
        560,
        lambda f: {"up"} | ({"space"} if 498 < f < 524 else set()),
        {5: tecla("return")},
    ),
    # 1 jugador → el Mago → Tormenta: los rayos caen sobre el bando rival.
    "guardianes": (
        64,
        lambda f: set(),
        {5: tecla("return"), 20: tecla("down"), 25: tecla("return"), 30: tecla("down"), 35: tecla("return")},
    ),
    # Lanza a tope y aletea sin parar.
    "pinball": (
        430,
        lambda f: {"space"} if 10 < f < 80 else ({"left", "right"} if f > 120 and f % 30 < 10 else set()),
        {5: tecla("space")},
    ),
    # Nueva cacería → nombre → Black Hollow; da vueltas cortando y disparando
    # hasta que la horda llena la plaza.
    "blood": (
        2400,
        lambda f: {"dsaw"[(f // 90) % 4], 1 if f % 40 < 20 else 2},
        {5: tecla("return"), 10: tecla("return"), 15: tecla("return"),
         **{f: [("mover", int(320 + 80 * math.cos(f / 25)), int(170 + 60 * math.sin(f / 25)))]
            + (tecla("1") if f % 100 == 0 else []) for f in range(20, 2400, 5)}},
    ),
}


def _publicar(accion):
    if accion[0] == "tecla":
        codigo = pygame.key.key_code(accion[1])
        for tipo in (pygame.KEYDOWN, pygame.KEYUP):
            pygame.event.post(pygame.event.Event(tipo, key=codigo, mod=0, unicode="", scancode=0))
    else:
        tipo, x, y = accion
        if tipo in ("clic", "mover"):
            pygame.event.post(pygame.event.Event(pygame.MOUSEMOTION, pos=(x, y), rel=(0, 0), buttons=(0, 0, 0)))
        botones = {"clic": (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP),
                   "pulsar": (pygame.MOUSEBUTTONDOWN,), "soltar": (pygame.MOUSEBUTTONUP,)}
        for tipo in botones.get(tipo, ()):
            pygame.event.post(pygame.event.Event(tipo, pos=(x, y), button=1))


def capturar(juego: str) -> Path:
    fotogramas, mantenidas, acciones = GUIONES[juego]
    carpeta = RAIZ / "games" / juego
    salida = SALIDA / f"{juego}.png"
    estado = {"f": 0}
    original_run, original_is_down, original_mouse = px.run, px.keyboard.is_down, px.mouse.is_down

    def is_down(*teclas):
        return any(t in mantenidas(estado["f"]) for t in teclas) or original_is_down(*teclas)

    def mouse_down(*botones):
        return any(b in mantenidas(estado["f"]) for b in botones) or original_mouse(*botones)

    def run(*args, **kwargs):
        juego_ns = sys._getframe(1).f_globals
        update = juego_ns.get("update")

        def update_guionado(dt):
            estado["f"] += 1
            for accion in acciones.get(estado["f"], []):
                _publicar(accion)  # llegan al juego en el fotograma siguiente
            if update:
                update(dt)

        juego_ns["update"] = update_guionado
        return original_run(*args, game=juego_ns, root=carpeta, **kwargs)

    core._options = core._Options(frames=fotogramas, fixed_step=True, screenshot=salida)
    px.run, px.keyboard.is_down, px.mouse.is_down = run, is_down, mouse_down
    cwd = os.getcwd()
    sys.path.insert(0, str(carpeta))
    os.chdir(carpeta)
    try:
        runpy.run_path(str(carpeta / "main.py"), run_name="__main__")
    finally:
        os.chdir(cwd)
        sys.path.remove(str(carpeta))
        px.run, px.keyboard.is_down, px.mouse.is_down = original_run, original_is_down, original_mouse
        core._options = core._Options()
        for nombre in list(sys.modules):  # Fortín tiene módulos propios: que no se mezclen
            modulo = getattr(sys.modules[nombre], "__file__", None) or ""
            if modulo.startswith(str(carpeta)):
                del sys.modules[nombre]
    return salida


if __name__ == "__main__":
    for nombre in sys.argv[1:] or GUIONES:
        print(capturar(nombre).relative_to(RAIZ))
