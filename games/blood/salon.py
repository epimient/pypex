"""El Salón de los Cazadores: clasificaciones y el historial completo (§17.3).

← → cambian de vista, ↑ ↓ (o la rueda) de página, Esc vuelve al menú.
"""

import pypex as px

import interfaz
import recursos
import registro
import titulo
from datos import BLOOD, GOLD, HEIGHT, IVORY, SCENARIOS, SILVER, WIDTH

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
    label = "  ·  ".join(f"[{name}]" if i == view else name for i, (name, _) in enumerate(VIEWS))
    interfaz.text(label, 0, 50, 10, IVORY, "center")
    visible, page_number, pages = registro.page(rows(), page_number)
    history = VIEWS[view][1] == "history"
    columns = [("#", 44), ("Cazador", 70), ("Puntos", 200), ("Título", 268), ("Escenario", 390), ("Tiempo", 500),
               ("Bajas", 552)]
    for title, x in columns:
        interfaz.text(title, x, 72, 10, SILVER)
    if not visible:
        interfaz.text("Aún no hay cacerías aquí. La noche espera.", 0, 160, 12, IVORY, "center")
    for i, run in enumerate(visible):
        y = 90 + i * 24
        place = page_number * registro.PAGE + i + 1
        abandoned = run["status"] != "completed"
        tone = (0.5, 0.47, 0.44) if abandoned else IVORY
        interfaz.text("—" if history else str(place), 44, y, 12, GOLD if place == 1 and not history else tone)
        interfaz.text(run["player_name"][:16], 70, y, 12, tone)
        interfaz.text(interfaz.number(run["score"]), 200, y, 12, tone)
        interfaz.text("Abandonada" if abandoned else run["title_id"], 268, y, 10, BLOOD if abandoned else tone)
        interfaz.text(SCENARIOS.get(run["scenario_id"], {"name": "?"})["name"][:16], 390, y, 10, tone)
        interfaz.text(interfaz.clock(run["survival_ms"] / 1000), 500, y, 10, tone)
        interfaz.text(str(run["kills"]), 552, y, 10, tone)
        interfaz.text(run["finished_at"][:10], 44, y + 12, 10, SILVER, a=0.7)
    interfaz.text(f"Página {page_number + 1} de {pages}  ·  Izquierda y derecha: vista  ·  Arriba y abajo: página  ·  Esc vuelve",
                  0, HEIGHT - 34, 10, SILVER, "center")
