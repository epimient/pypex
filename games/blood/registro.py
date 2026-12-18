"""El Salón de los Cazadores: todas las cacerías guardadas, sin límite (§17.3, §20).

Se guardan con ``px.save`` en la carpeta del usuario, como una lista de
partidas en ``salon.json``. Ninguna se borra. Las clasificaciones solo cuentan
las cacerías terminadas (``completed``) con el balance actual; el historial
muestra todas, también las abandonadas.

Orden de la clasificación: más puntos; si empatan, más tiempo vivo, más
eliminaciones, terminada antes y, por último, su identificador.
"""

import pypex as px
from datos import RULES_VERSION

FILE = "salon"
PAGE = 8


def load_runs():
    runs = px.save.read(FILE, default=[])
    return runs if isinstance(runs, list) else []


def save_run(run):
    """Guarda una cacería una sola vez: si ya está (mismo ``run_id``), no la duplica.

    Devuelve ``True`` si queda guardada; si el disco falla, ``False``, y el
    juego avisa en lugar de dar la marca por registrada.
    """
    runs = load_runs()
    if any(saved.get("run_id") == run["run_id"] for saved in runs):
        return True
    try:
        px.save.write(FILE, runs + [run])
    except OSError:
        return False
    return True


def sort_key(run):
    return (-run["score"], -run["survival_ms"], -run["kills"], run["finished_at"], run["run_id"])


def ranking(runs, scenario=None):
    """Clasificación general o de un escenario: terminadas, con el balance actual, ordenadas."""
    valid = [run for run in runs if run.get("status") == "completed" and run.get("rules_version") == RULES_VERSION
             and (scenario is None or run.get("scenario_id") == scenario)]
    return sorted(valid, key=sort_key)


def history(runs):
    """Todas las cacerías, la más reciente primero."""
    return sorted(runs, key=lambda run: (run["finished_at"], run["run_id"]), reverse=True)


def page(rows, number, size=PAGE):
    """Las filas de la página ``number`` (desde 0) y cuántas páginas hay."""
    pages = max(1, -(-len(rows) // size))
    number = max(0, min(number, pages - 1))
    return rows[number * size:(number + 1) * size], number, pages


def position(rows, run_id):
    """Puesto (desde 1) de una cacería en una clasificación, o ``None``."""
    for i, run in enumerate(rows):
        if run["run_id"] == run_id:
            return i + 1
    return None


def records_beaten(runs, run):
    """Qué récords supera ``run`` frente a las cacerías guardadas antes:
    ``"general"``, ``"scenario"`` o ``"personal"`` (solo el mayor)."""
    if run["score"] <= 0:
        return None
    before = [r for r in ranking(runs) if r["run_id"] != run["run_id"]]
    if not before or run["score"] > before[0]["score"]:
        return "general"
    same_map = [r for r in before if r["scenario_id"] == run["scenario_id"]]
    if not same_map or run["score"] > same_map[0]["score"]:
        return "scenario"
    mine = [r for r in before if r["player_name"] == run["player_name"]]
    if not mine or run["score"] > mine[0]["score"]:
        return "personal"
    return None
