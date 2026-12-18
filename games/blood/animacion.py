"""Animación de las figuras: qué hacen (quieto, caminar, atacar…) y cómo se dibujan.

Si hay una tira de fotogramas para esa figura, acción y dirección
(``assets/anim/<figura>_<acción>_<dirección>_<n>.png``, ver
``assets/make_animations.py``), se usa. Si no, la figura de siempre se anima
por partes: el cuerpo respira, se balancea y se inclina, y las piernas
(las últimas filas de la imagen) dan pasos.
"""

import math

import pypex as px

import recursos

# Cuánto dura cada acción que no se repite, en segundos. «windup» es lo que tarda
# una criatura en preparar su golpe; se le pasa el avance ya escalado a esta duración.
LENGTH = {"attack": 0.16, "shoot": 0.12, "hurt": 0.15, "dodge": 0.22, "dead": 0.6, "windup": 0.6, "dash": 0.45}
LOOPS = {"idle": 6, "walk": 10}  # fotogramas por segundo de las que se repiten
LEGS = 6  # filas de la figura que son piernas


DIRECTIONS = ("down", "downright", "right", "upright", "up")  # la izquierda es la derecha volteada
# Si falta la tira de una dirección, las más parecidas, en orden.
NEAREST = {"down": ("down", "downright", "right"), "downright": ("downright", "right", "down"),
           "right": ("right", "downright", "upright"), "upright": ("upright", "right", "up"),
           "up": ("up", "upright", "right")}


def direction_of(angle):
    """Hacia dónde mira quien apunta con ese ángulo (y hacia abajo en la pantalla):
    una de DIRECTIONS; si apunta a la izquierda, se dibuja volteada."""
    s = math.sin(angle)
    if s > 0.92:  # más de 67,5° hacia abajo
        return "down"
    if s > 0.38:
        return "downright"
    if s >= -0.38:
        return "right"
    return "upright" if s >= -0.92 else "up"


def strip(figure, action, direction):
    """Los fotogramas de esa acción, o ``None``. Prueba la dirección y las más parecidas,
    y para ``hunter_sword`` también ``hunter``."""
    names = [figure] + ([figure.split("_")[0]] if figure.startswith("hunter_") else [])
    for name in names:
        for way in NEAREST[direction]:
            found = recursos.strips.get((name, action, way))
            if found:
                return found
    return None


def frame_index(action, time, count):
    if action in LOOPS:
        return int(time * LOOPS[action]) % count
    return min(count - 1, int(time / LENGTH[action] * count))


def pose(action, time, facing, side=1):
    """Movimiento de la figura entera para animarla sin fotogramas:
    (dx, dy, giro, escala x, escala y, paso de las piernas o None)."""
    u = min(1.0, time / LENGTH[action]) if action in LENGTH else 0.0
    if action == "idle":
        b = math.sin(time * 2.5)
        return 0, 0, 0.0, 1 - 0.012 * b, 1 + 0.025 * b, None
    if action == "walk":
        step = time * 10  # radianes del ciclo: dos pasos por vuelta
        return 0, -abs(math.sin(step)) * 1.5, 0.06 * math.sin(step), 1, 1, step
    if action == "attack":
        if u < 0.3:  # se echa atrás un instante y luego golpea
            return -1 * facing, 0, -0.12 * facing, 0.95, 1.04, None
        k = 1 - (u - 0.3) / 0.7
        return 3 * facing * k, 0, 0.24 * facing * k, 1 + 0.08 * k, 1 - 0.06 * k, None
    if action == "shoot":
        k = 1 - u
        return -2 * facing * k, 0, -0.08 * facing * k, 1, 1 - 0.05 * k, None
    if action == "hurt":
        k = 1 - u  # se dobla, apartándose de quien le pega
        return -2 * side * k, 0, -0.3 * side * k, 1 + 0.12 * k, 1 - 0.12 * k, None
    if action == "dodge":
        return 0, -2 * math.sin(u * math.pi), math.tau * u * facing, 0.85, 0.85, None
    if action == "windup":  # se agacha, tiembla y se echa atrás: va a golpear
        return math.sin(time * 60) * 0.6 * u, 0, -0.15 * facing * u, 1 + 0.05 * u, 1 - 0.12 * u, None
    if action == "dash":
        return 0, 0, 0.2 * facing, 1.1, 0.92, None
    if action == "dead":  # cae con un rebote y se queda tendido
        fall = 1.45 * (u * u if u < 0.75 else 1 + 0.08 * math.sin((u - 0.75) * 4 * math.pi) * (1 - u) * 4)
        return 0, 0, -fall * facing, 1, 1, None
    raise ValueError(f"acción desconocida: {action!r}")


_quads = {}


def _parts(sprite):
    """Recortes del cuerpo y de cada pierna, preparados una vez por imagen."""
    key = (sprite.width, sprite.height)
    if key not in _quads:
        w, h = key
        legs = min(LEGS, h // 3)
        half = w // 2
        _quads[key] = (px.graphics.new_quad(0, 0, w, h - legs),
                       ((0, half, px.graphics.new_quad(0, h - legs, half, legs)),
                        (half, w - half, px.graphics.new_quad(half, h - legs, w - half, legs))), legs)
    return _quads[key]


def draw(figure, action, time, x, y, facing, flash=False, direction="right", side=1, sink=1.0):
    """Dibuja ``figure`` con los pies en ``(x, y)``. ``side`` es el lado del que viene
    un golpe; ``sink`` encoge al caído mientras se hunde en el suelo."""
    flip = facing < 0
    frames = strip(figure, action, direction)
    if frames:
        sprite, quads = frames["flash" if flash else "image"], frames["quads"]
        quad = quads[frame_index(action, time, len(quads))]
        flip = flip and direction not in ("down", "up")
        px.graphics.draw(sprite, x, y, quad=quad, flip_x=flip, scale_y=sink, origin_x=frames["width"] / 2,
                         origin_y=frames["height"])
        return
    sprite = recursos.images[figure + "_flash" if flash else figure]
    dx, dy, angle, sx, sy, step = pose(action, time, facing, side)
    w, h = sprite.width, sprite.height
    if step is None:
        px.graphics.draw(sprite, x + dx, y + dy, flip_x=flip, angle=angle, scale_x=sx, scale_y=sy * sink,
                         origin_x=w / 2, origin_y=h)
        return
    body, legs, leg_h = _parts(sprite)
    for i, (start, width, quad) in enumerate(legs):  # una pierna sube mientras la otra apoya
        lift = max(0.0, math.sin(step + i * math.pi)) * 1.5
        left = w - start - width if flip else start
        px.graphics.draw(sprite, round(x - w / 2 + left), round(y - leg_h - lift), quad=quad, flip_x=flip)
    px.graphics.draw(sprite, x + dx, y + dy - leg_h, quad=body, flip_x=flip, angle=angle, scale_x=sx, scale_y=sy,
                     origin_x=w / 2, origin_y=h - leg_h)
