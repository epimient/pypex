"""Lo que comparten las escenas: el nombre del cazador y los ajustes.

Los ajustes se guardan con ``px.save`` en ``ajustes.json`` y duran entre
partidas. El juego los lee con ``estado.settings["shake"]``…
"""

import pypex as px

DEFAULTS = {
    "name": "",
    "shake": True,      # temblor de cámara
    "flashes": True,    # destellos blancos y rojos
    "messages": True,   # frases secundarias del narrador (los avisos importantes salen siempre)
    "music": 0.6,
    "effects": 0.8,
    "fullscreen": False,
}
settings = dict(DEFAULTS)


def load_settings():
    saved = px.save.read("ajustes", default={})
    settings.clear()
    settings.update(DEFAULTS)
    if isinstance(saved, dict):
        settings.update({key: value for key, value in saved.items()
                         if key in DEFAULTS and type(value) is type(DEFAULTS[key])})


def set_fullscreen(enabled):
    """Pone o quita la pantalla completa y lo recuerda para la próxima vez."""
    settings["fullscreen"] = enabled
    px.window.set_fullscreen(enabled)
    save_settings()


def save_settings():
    try:
        px.save.write("ajustes", settings)
    except OSError:
        pass  # sin disco, los ajustes valen para esta sesión
