"""El Salón de los Cazadores: clasificaciones y el historial completo (§17.3).

← → cambian de vista, ↑ ↓ (o la rueda) de página, Esc vuelve al menú.
"""

import pypex as px

import interfaz
import recursos
import registro
import titulo
from datos import EMBER, GOLD, HEIGHT, IVORY, SCENARIOS, SILVER, WIDTH

VIEWS = [("General", None)] + [(info["name"], key) for key, info in SCENARIOS.items()] + [("Historial", "history")]
view = 0
page_number = 0
runs = []


def enter(scenario=None):
    global view, page_number, runs
    runs = registro.load_runs()
    view = next((i for i, (_, key) in enumerate(VIEWS) if key == scenario), 0)
    page_number = 0


def rows():
    key = VIEWS[view][1]
    if key == "history":
        return registro.history(runs)
    return registro.ranking(runs, key)


def keypressed(key):
    global view, page_number
    if key in ("left", "a"):
        view, page_number = (view - 1) % len(VIEWS), 0
    elif key in ("right", "d"):
        view, page_number = (view + 1) % len(VIEWS), 0
    elif key in ("down", "s", "pagedown"):
        page_number += 1
    elif key in ("up", "w", "pageup"):
        page_number = max(0, page_number - 1)
    elif key in ("escape", "return", "backspace"):
        px.scene.switch(titulo)


def gamepadpressed(gamepad, button):
    mapping = {"dpleft": "left", "dpright": "right", "dpdown": "down", "dpup": "up", "b": "escape"}
    if button in mapping:
        keypressed(mapping[button])


def wheelmoved(x, y):
    keypressed("up" if y > 0 else "down")


def mousepressed(x, y, button):
    if button == 1:
        keypressed("right" if x > WIDTH / 2 else "left")
    elif button == 2:
        keypressed("escape")


def draw():
    global page_number
    px.graphics.set_color(1, 1, 1)
    px.graphics.draw(recursos.images["title"])
    interfaz.veil(0.72)
    interfaz.panel(30, 16, WIDTH - 60, HEIGHT - 32)
    interfaz.text("SALÓN DE LOS CAZADORES", 0, 24, 18, GOLD, "center")
    recursos.font(10)
    widths = [recursos.fonts[10].measure(name)[0] for name, _ in VIEWS]
    x = (WIDTH - sum(widths) - 22 * (len(VIEWS) - 1)) / 2
    for i, (name, _) in enumerate(VIEWS):  # pestañas: la abierta, en oro y subrayada
        interfaz.text(name, x, 50, 10, GOLD if i == view else SILVER)
        if i == view:
            px.graphics.rectangle("fill", x, 64, widths[i], 2)
        x += widths[i] + 22
    visible, page_number, pages = registro.page(rows(), page_number)
    history = VIEWS[view][1] == "history"
    # Cada columna: título, x, ancho y alineación; las cifras, a la derecha, se comparan de un vistazo.
    columns = [("#", 40, 20, "left"), ("Cazador", 62, 130, "left"), ("Puntos", 176, 60, "right"),
               ("Título", 248, 125, "left"), ("Escenario", 376, 90, "left"), ("Tiempo", 456, 40, "right"),
               ("Bajas", 500, 34, "right"), ("Fecha", 542, 60, "right")]
    for title, x, width, align in columns:
        interfaz.text(title, x, 72, 10, SILVER, align, width)
    if not visible:
        interfaz.text("Aún no hay cacerías aquí. La noche espera.", 0, 160, 12, IVORY, "center")
    for i, run in enumerate(visible):
        y = 90 + i * 26
        if i % 2 == 0:
            interfaz.color(IVORY, 0.05)
            px.graphics.rectangle("fill", 36, y - 5, WIDTH - 72, 26)
        place = page_number * registro.PAGE + i + 1
        abandoned = run["status"] != "completed"
        tone = (0.62, 0.59, 0.55) if abandoned else IVORY
        cells = ["—" if history else str(place), run["player_name"][:16], interfaz.number(run["score"]),
                 "Abandonada" if abandoned else run["title_id"],
                 SCENARIOS.get(run["scenario_id"], {"name": "?"})["name"][:16],
                 interfaz.clock(run["survival_ms"] / 1000), str(run["kills"]), run["finished_at"][:10]]
        for j, (cell, (_, x, width, align)) in enumerate(zip(cells, columns)):
            rgb = GOLD if place == 1 and not history and j == 0 else EMBER if abandoned and j == 3 else tone
            interfaz.text(cell, x, y if j < 3 else y + 1, 12 if j < 3 else 10, rgb, align, width)
    interfaz.text(f"Página {page_number + 1} de {pages}  ·  Izquierda y derecha: vista  ·  Arriba y abajo: página  ·  Esc o B: volver",
                  0, HEIGHT - 36, 10, SILVER, "center")
