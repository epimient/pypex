"""Las cifras y los textos de The Blood Hunt, tal como los propone el documento
maestro (THE_BLOOD_HUNT_DOCUMENTO_MAESTRO.md). Cambiar el balance es cambiar
este archivo; RULES_VERSION separa en el Salón las partidas de cada balance.
"""

WIDTH, HEIGHT = 640, 360
RULES_VERSION = "1"

# Colores de la paleta (§15.2), de 0 a 1.
ABYSS = (0.035, 0.043, 0.07)
BLOOD = (0.58, 0.1, 0.137)
EMBER = (0.95, 0.42, 0.38)  # el carmesí de los textos: BLOOD es demasiado oscuro para leerlo
IVORY = (0.79, 0.73, 0.64)
ASH = (0.2, 0.235, 0.29)
FIRE = (0.72, 0.47, 0.22)
GOLD = (0.95, 0.78, 0.38)
SILVER = (0.72, 0.74, 0.78)

# --- El cazador (§3.2) -------------------------------------------------------------

HUNTER = {
    "health": 100, "stamina": 100, "speed": 105, "crit": 0.05, "radius": 7,
    "dodge_cost": 30, "dodge_time": 0.22, "dodge_speed": 290,
    "stamina_regen": 32, "stamina_wait": 0.6,  # s sin gastar antes de recuperarse
    "invulnerable_after_hit": 0.7,
}

# --- Armas (§8) ----------------------------------------------------------------------
# Espada: arco delante del cazador. Ballesta: virotes con cargador y recarga.

WEAPONS = {
    "sword": {"name": "Espada de plata", "damage": 15, "interval": 0.36, "reach": 34, "arc": 120,
              "active": 0.1, "knockback": 150},
    "crossbow": {"name": "Ballesta", "damage": 20, "interval": 0.28, "speed": 430, "range": 330,
                 "magazine": 6, "reload": 1.1, "pierce": 1, "knockback": 70, "bolts": 1},
}

# --- Bestiario (§7) ----------------------------------------------------------------
# points: puntos base de la tabla del documento. xp: experiencia. Las demás
# cifras son de balance inicial: vida, velocidad (px/s), daño por contacto y
# radio de choque.

ENEMIES = {
    "villager": {"name": "Aldeano convertido", "points": 10, "xp": 1, "health": 22, "speed": 40,
                 "damage": 8, "radius": 7, "sprite": "villager"},
    "villager_woman": {"name": "Aldeana convertida", "points": 10, "xp": 1, "health": 22, "speed": 43,
                       "damage": 8, "radius": 7, "sprite": "villager_woman"},
    "monk": {"name": "Monje profanado", "points": 25, "xp": 2, "health": 50, "speed": 36,
             "damage": 10, "radius": 8, "sprite": "monk"},
    "crawler": {"name": "Reptante", "points": 30, "xp": 2, "health": 26, "speed": 78,
                "damage": 9, "radius": 8, "sprite": "crawler"},
    "stalker": {"name": "Acechador", "points": 50, "xp": 3, "health": 34, "speed": 66,
                "damage": 11, "radius": 8, "sprite": "stalker", "flank": True},
    "flayed": {"name": "Desollado", "points": 150, "xp": 8, "health": 190, "speed": 27,
               "damage": 24, "radius": 11, "sprite": "flayed", "slam": True, "heavy": True},
    "bat": {"name": "Murciélago de sangre", "points": 15, "xp": 1, "health": 8, "speed": 96,
            "damage": 5, "radius": 6, "sprite": "bat", "flying": True},
    "baron": {"name": "Barón de sangre", "points": 500, "xp": 25, "health": 650, "speed": 42,
              "damage": 20, "radius": 10, "sprite": "baron", "dash": True, "heavy": True, "elite": True},
}

# Las descripciones del Bestiario, escritas desde la Orden (§16.4).
LORE = {
    "villager": "Vecinos de Black Hollow. Ya no recuerdan su nombre, solo el hambre.",
    "villager_woman": "Llegan en grupo y rodean. Uno a uno caen fácil; juntos, no.",
    "monk": "Los rezos ya no los protegen, pero su hábito aguanta más golpes.",
    "crawler": "Corre a cuatro patas. Escucharás sus uñas antes de verlo.",
    "stalker": "No viene de frente: busca tu costado y te corta el paso.",
    "flayed": "Lento y enorme. Cuando levante los brazos, apártate.",
    "bat": "Vuelan en enjambre y en zigzag. Poca vida, mucha molestia.",
    "baron": "Un noble de sangre. Se agacha antes de lanzarse entre las sombras.",
}

# Composición de la horda según el tiempo (§9.2): desde qué minuto entra cada
# criatura y con qué peso. La horda nunca se acaba; crece con el tiempo.
HORDE = [
    (0.0, {"villager": 6, "villager_woman": 6}),
    (1.0, {"villager": 6, "villager_woman": 6, "bat": 2}),
    (2.0, {"villager": 5, "villager_woman": 5, "stalker": 3, "monk": 2, "bat": 2}),
    (5.0, {"villager": 4, "villager_woman": 4, "stalker": 3, "monk": 3, "crawler": 3, "flayed": 1, "bat": 3}),
    (10.0, {"villager": 3, "villager_woman": 3, "stalker": 4, "monk": 3, "crawler": 4, "flayed": 2, "bat": 4}),
]
GROUP = {"villager": (2, 5), "villager_woman": (2, 5), "bat": (4, 8), "monk": (1, 3), "crawler": (1, 3),
         "stalker": (1, 2), "flayed": (1, 1)}
SPAWN = {
    "rate": 2.0,         # criaturas por segundo al empezar
    "rate_growth": 0.4,  # más por minuto
    "rate_max": 8.0,
    "alive": 45,         # cuántas a la vez al empezar
    "alive_growth": 10,  # más por minuto
    "alive_max": 150,    # límite de rendimiento y legibilidad (§9.3)
    "health_growth": 0.06,  # vida +6 % por minuto, hasta el doble
    "elite_first": 4.0,  # minuto del primer barón; después, cada elite_every
    "elite_every": 3.0,
}

# --- Rachas (§11) -----------------------------------------------------------------

COMBO_WINDOW = 4.0  # segundos sin eliminar antes de que se rompa
COMBO_RANKS = [  # (eliminaciones, multiplicador, anuncio)
    (0, 1.0, "CACERÍA INICIADA"),
    (5, 1.2, "LA CACERÍA HA COMENZADO"),
    (10, 1.5, "SED DE JUSTICIA"),
    (25, 2.0, "VERDUGO DE LA NOCHE"),
    (50, 3.0, "FRENESÍ CARMESÍ"),
    (100, 5.0, "MASACRE SAGRADA"),
    (200, 7.0, "AZOTE DE LOS INMORTALES"),
    (500, 10.0, "LA MUERTE TE TEME"),
    (1000, 15.0, "LEYENDA DEL ÚLTIMO SOL"),
]
SURVIVAL_BONUS = 100  # puntos por minuto completo, sin multiplicador (§10.2)

# --- Títulos finales (§17.2) ------------------------------------------------------

TITLES = [
    (0, "Alma perdida"), (1000, "Iniciado de la Orden"), (5000, "Cazador nocturno"),
    (10000, "Exterminador"), (25000, "Verdugo carmesí"), (50000, "Inquisidor de plata"),
    (100000, "Azote vampírico"), (250000, "Heraldo del amanecer"),
    (500000, "Demonio de los condenados"), (1000000, "Leyenda del Último Sol"),
]

# --- Acontecimientos (§13) ---------------------------------------------------------

BLOOD_MOON = {"first": 3.0, "every": (3.5, 5.0), "length": 60.0, "points": 2.0, "spawn": 1.5}

# --- Escenarios (§6) ------------------------------------------------------------------

SCENARIOS = {
    "black_hollow": {"name": "Black Hollow", "subtitle": "El pueblo donde comenzó la Gran Conversión",
                     "entry": "Aquí comenzó la maldición. Aquí comenzará tu leyenda.", "ready": True},
    "forest": {"name": "Bosque de los Condenados", "subtitle": "El camino que los vivos dejaron de cruzar",
               "entry": "El bosque conoce tu nombre. Los muertos también.", "ready": False},
    "castle": {"name": "Castillo Carmesí", "subtitle": "El dominio de los antiguos señores",
               "entry": "Has entrado en el reino de los inmortales. Enséñales a morir.", "ready": False},
}

# --- Experiencia y mejoras (§14) ----------------------------------------------------


def xp_for_level(level):
    """Experiencia necesaria para pasar de ``level`` al siguiente."""
    return 5 + 4 * (level - 1) + (level - 1) ** 2 // 3


UPGRADES = {
    "silver": {"name": "Plata afilada", "text": "+20 % de daño con todas las armas.", "max": 5},
    "wide": {"name": "Corte amplio", "text": "La espada llega un 15 % más lejos y abarca más.", "max": 4},
    "quick": {"name": "Mano rápida", "text": "La espada ataca un 12 % más rápido.", "max": 4},
    "double": {"name": "Virote doble", "text": "La ballesta dispara un virote más, en abanico.", "max": 2},
    "pierce": {"name": "Virotes perforantes", "text": "Cada virote atraviesa una criatura más.", "max": 3},
    "quiver": {"name": "Carcaj de la Orden", "text": "+3 virotes por carga y recarga más rápida.", "max": 3},
    "vigor": {"name": "Vigor", "text": "+20 de salud máxima y cura 20.", "max": 5},
    "feet": {"name": "Pies ligeros", "text": "+8 % de velocidad.", "max": 3},
    "breath": {"name": "Aliento", "text": "+25 de resistencia y se recupera antes.", "max": 3},
    "crit": {"name": "Ojo del cazador", "text": "+5 % de golpe crítico (daño doble).", "max": 4},
}
FALLBACK_UPGRADE = {"name": "Agua de la Orden", "text": "Cura 30 de salud."}

# --- Narrador (§12) -------------------------------------------------------------------
# Prioridades: 3 crítica, 2 alta, 1 media, 0 baja. Duración en segundos.

PRIORITY_TIME = {3: 2.6, 2: 1.9, 1: 1.6, 0: 1.1}
MINOR_COOLDOWN = 6.0  # segundos mínimos entre frases de prioridad baja

PHRASES = {
    "start": ["La noche reclama sus almas.", "El Último Sol aún no se ha apagado.",
              "Levanta tu acero, cazador.", "Los condenados aguardan tu llegada."],
    "first_blood": ["La primera sangre ha sido derramada."],
    "combat": ["Otro condenado vuelve al silencio.", "Que la plata haga justicia.", "¡Juicio de plata!",
               "¡Purificación!", "Por aquellos que no pudieron luchar."],
    "multi": ["Tu acero no conoce descanso.", "La horda comienza a quebrarse."],
    "rank": ["Que la sangre de los condenados ilumine tu camino.", "La noche se arrodilla ante ti.",
             "Ya no eres la presa.", "Hasta los inmortales susurran tu nombre."],
    "broken": ["La oscuridad recupera el aliento.", "El frenesí se desvanece. Tu acero permanece.",
               "Reúne tus fuerzas, cazador."],
    "low_health": ["Tu corazón aún late, cazador.", "Mientras respires, existe esperanza.",
                   "La muerte tendrá que esperar.", "La llama de la Orden no se apaga."],
    "elite": ["La sangre antigua ha despertado.", "Un noble reclama tu sangre.",
              "Los condenados han encontrado a su señor."],
    "elite_down": ["Incluso los inmortales perecen.", "Otro señor de la noche cae ante el Último Sol."],
    "record": ["Tu nombre será recordado.", "Un nuevo cazador se alza entre las leyendas.",
               "Ninguna crónica había escrito esta hazaña.", "Has superado las marcas del pasado."],
    "death": ["Tu llama se ha apagado, pero no tu legado.", "La Orden conservará tu nombre.",
              "La noche permanece. Tu historia también."],
}
SURVIVAL_PHRASES = {5: "La oscuridad esperaba tu caída.", 10: "La noche comienza a temerte.",
                    15: "Tu voluntad desafía la maldición.", 20: "El valle recuerda a los valientes.",
                    30: "Ya no eres la presa.", 60: "La Orden escribirá tu nombre entre sus leyendas."}
