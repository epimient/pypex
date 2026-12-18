"""Las reglas de The Blood Hunt que no dibujan nada: rachas, puntos, títulos,
horda, mejoras y narrador. Se pueden probar sin abrir ninguna ventana.

El orden de una eliminación es siempre el del documento (§19.3): se confirma
una sola vez, se actualiza la racha, se calculan los puntos con el
multiplicador nuevo, se suma la experiencia y, por último, se anuncia.
"""

import math

from datos import (COMBO_RANKS, COMBO_WINDOW, FALLBACK_UPGRADE, HORDE, MINOR_COOLDOWN, PHRASES,
                   PRIORITY_TIME, SPAWN, TITLES, UPGRADES)

# --- Rachas ---------------------------------------------------------------------------


def new_combo():
    return {"count": 0, "timer": 0.0, "rank": 0, "best": 0}


def rank_of(count):
    """El rango más alto alcanzado con ``count`` eliminaciones seguidas."""
    rank = 0
    for i, (needed, _, _) in enumerate(COMBO_RANKS):
        if count >= needed:
            rank = i
    return rank


def multiplier(combo):
    return COMBO_RANKS[combo["rank"]][1]


def combo_kill(combo):
    """Suma una eliminación. Devuelve el anuncio del rango nuevo o ``None``.

    Si se cruzan varios umbrales a la vez, solo se anuncia el más alto, y
    cada uno se anuncia una sola vez por racha.
    """
    combo["count"] += 1
    combo["timer"] = COMBO_WINDOW
    combo["best"] = max(combo["best"], combo["count"])
    rank = rank_of(combo["count"])
    if rank > combo["rank"]:
        combo["rank"] = rank
        return COMBO_RANKS[rank][2]
    return None


def combo_tick(combo, dt):
    """Consume la ventana. Devuelve las eliminaciones de la racha si se acaba de romper."""
    if combo["count"] == 0:
        return 0
    combo["timer"] -= dt
    if combo["timer"] > 0:
        return 0
    broken = combo["count"]
    combo["count"], combo["timer"], combo["rank"] = 0, 0.0, 0
    return broken


# --- Puntos y títulos -------------------------------------------------------------------


def kill_points(base, combo_multiplier, event_multiplier=1.0):
    """Puntos de una eliminación, redondeados hacia abajo (§10.2)."""
    return math.floor(base * combo_multiplier * event_multiplier + 1e-9)


def title_for(score):
    return [name for needed, name in TITLES if score >= needed][-1]


# --- Horda -------------------------------------------------------------------------------


def horde_weights(minutes):
    """Qué criaturas pueden salir a este minuto y con qué peso."""
    weights = HORDE[0][1]
    for start, table in HORDE:
        if minutes >= start:
            weights = table
    return weights


def spawn_rate(minutes, event_multiplier=1.0):
    """Criaturas por segundo: crece con el tiempo hasta un tope, nunca se detiene."""
    return min(SPAWN["rate_max"], SPAWN["rate"] + SPAWN["rate_growth"] * minutes) * event_multiplier


def max_alive(minutes):
    return min(SPAWN["alive_max"], int(SPAWN["alive"] + SPAWN["alive_growth"] * minutes))


def health_scale(minutes):
    return min(2.0, 1.0 + SPAWN["health_growth"] * minutes)


def pick_weighted(weights, rng):
    total = sum(weights.values())
    roll = rng.uniform(0, total)
    for name, weight in weights.items():
        roll -= weight
        if roll <= 0:
            return name
    return list(weights)[-1]  # por redondeo, el último


# --- Mejoras -----------------------------------------------------------------------------


def upgrade_choices(levels, rng, count=3):
    """Hasta tres mejoras distintas que aún no llegaron a su máximo (§14.2).

    Si ya no queda ninguna, la única opción es la de reserva (``"fallback"``).
    """
    valid = [key for key, upgrade in UPGRADES.items() if levels.get(key, 0) < upgrade["max"]]
    rng.shuffle(valid)
    return valid[:count] or ["fallback"]


def upgrade_info(key):
    return FALLBACK_UPGRADE if key == "fallback" else UPGRADES[key]


# --- Narrador -----------------------------------------------------------------------------


def new_announcer():
    """Dos bandas como máximo (§12.3): la principal y una secundaria, debajo."""
    return {"main": None, "second": None, "last_minor": -MINOR_COOLDOWN, "last_phrase": {}}


def announce(announcer, now, title, priority, line="", color=None):
    """Pone un anuncio. Uno de prioridad igual o mayor sustituye al principal; uno
    menor pasa a la banda secundaria. Las frases de prioridad baja respetan una
    pausa mínima entre ellas. Devuelve si se mostró."""
    if priority == 0:
        if now - announcer["last_minor"] < MINOR_COOLDOWN:
            return False
        announcer["last_minor"] = now
    shown = {"title": title, "line": line, "priority": priority, "time": PRIORITY_TIME[priority],
             "length": PRIORITY_TIME[priority], "color": color}
    current = announcer["main"]
    if current is None or priority >= current["priority"]:
        if current is not None and current["priority"] > 0 and priority > current["priority"]:
            announcer["second"] = None
        announcer["main"] = shown
    else:
        announcer["second"] = shown
    return True


def announcer_tick(announcer, dt):
    for band in ("main", "second"):
        shown = announcer[band]
        if shown is not None:
            shown["time"] -= dt
            if shown["time"] <= 0:
                announcer[band] = None
    if announcer["main"] is None and announcer["second"] is not None:
        announcer["main"], announcer["second"] = announcer["second"], None


def phrase(announcer, kind, rng):
    """Una frase de ese tipo, distinta de la última que salió si hay otras."""
    options = PHRASES[kind]
    last = announcer["last_phrase"].get(kind)
    choices = [p for p in options if p != last] or options
    chosen = rng.choice(choices)
    announcer["last_phrase"][kind] = chosen
    return chosen
