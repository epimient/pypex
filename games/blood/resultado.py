"""La noche te ha reclamado: resultado, título y puesto en el Salón (§17.1)."""

import pypex as px

import caceria
import interfaz
import registro
import salon
import titulo
from datos import BLOOD, GOLD, IVORY, SCENARIOS, SILVER, WIDTH

RECORDS = {"general": "NUEVO RÉCORD GENERAL", "scenario": "NUEVO RÉCORD DEL ESCENARIO",
           "personal": "NUEVA MEJOR MARCA PERSONAL"}
record = {}
menu = None
place = None
time = 0.0


def enter(result):
    global record, menu, place, time
    record, time = result, 0.0
    menu = interfaz.new_menu(["Nueva cacería", "Salón de los Cazadores", "Menú principal"], WIDTH / 2 - 100, 268, 200, 20, 12)
    rows = registro.ranking(registro.load_runs(), record["scenario_id"])
    place = registro.position(rows, record["run_id"])


def update(dt):
    global time
    time += dt


def pick(i):
    if i == 0:
        px.scene.switch(caceria, record["scenario_id"], record["player_name"])
    elif i == 1:
        px.scene.switch(salon, record["scenario_id"])
    else:
        px.scene.switch(titulo)


def keypressed(key):
    chosen = interfaz.menu_key(menu, key)
    if chosen is not None and time > 0.6:
        pick(chosen)


def gamepadpressed(gamepad, button):
    chosen = interfaz.menu_pad(menu, button)
    if chosen is not None and time > 0.6:
        pick(chosen)


def mousemoved(x, y, dx, dy):
    i = interfaz.menu_at(menu, x, y)
    if i is not None:
        menu["selected"] = i


def mousepressed(x, y, button):
    i = interfaz.menu_at(menu, x, y)
    if button == 1 and i is not None and time > 0.6:
        pick(i)


def draw():
    interfaz.veil(0.75)
    interfaz.panel(WIDTH / 2 - 200, 26, 400, 314)
    interfaz.text("LA NOCHE TE HA RECLAMADO", 0, 38, 18, BLOOD, "center")
    interfaz.text(record["title_id"].upper(), 0, 66, 26, GOLD, "center")
    interfaz.text(f"{interfaz.number(record['score'])} PTS", 0, 98, 26, IVORY, "center")
    if record.get("record"):
        interfaz.text(RECORDS[record["record"]], 0, 130, 12, GOLD, "center")
    rows = [("Escenario", SCENARIOS[record["scenario_id"]]["name"]),
            ("Tiempo", interfaz.clock(record["survival_ms"] / 1000)),
            ("Enemigos eliminados", str(record["kills"])), ("Nobles abatidos", str(record["bosses_defeated"])),
            ("Nivel alcanzado", str(record["level_reached"])), ("Racha máxima", str(record["max_combo"])),
            ("Puesto en el escenario", str(place) if place else "—")]
    for i, (label, value) in enumerate(rows):
        x = WIDTH / 2 - 180 + (i % 2) * 190
        y = 150 + (i // 2) * 24
        interfaz.text(label, x, y, 10, SILVER)
        interfaz.text(value, x, y + 10, 12, IVORY)
    if not record.get("saved", True):
        interfaz.text("No se pudo guardar en el Salón: comprueba el disco.", 0, 250, 10, BLOOD, "center")
    interfaz.draw_menu(menu, time)
