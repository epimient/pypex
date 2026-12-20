# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Física: cuerpos que caen, ruedan, rebotan y se apilan (desde 0.11, D-060 y D-072).

Necesita el extra de física: ``pip install "pypex-engine[physics]"``::

    def load():
        global world, ball
        world = px.physics.new_world(gravity_y=900)
        px.physics.new_edge(world, 0, 440, 640, 440)
        ball = px.physics.new_body(world, 320, 50)
        px.physics.new_circle(ball, 20, restitution=0.8)

    def update(dt):
        world.update(dt)

    def draw():
        px.graphics.circle("fill", *ball.get_position(), 20)

Medidas en píxeles, ángulos en radianes e ``y`` hacia abajo, como en
``px.graphics``. Por debajo está pymunk; ``world.get_space()`` lo da entero.
"""

from __future__ import annotations

import importlib
import math
from collections.abc import Callable
from typing import Any

from . import graphics
from .graphics import _number, _vertices

__all__ = [
    "debug_draw", "new_body", "new_circle", "new_edge", "new_polygon", "new_rectangle", "new_revolute_joint",
    "new_rope_joint", "new_spring_joint", "new_world",
]

STEP = 1 / 120  # paso fijo: estable y repetible
MAX_FREQUENCY = 30  # un muelle más rápido se descontrolaría con ese paso
KINDS = ("dynamic", "static", "kinematic")


def _pymunk() -> Any:
    """pymunk, solo al usarlo. Sin ``import pymunk``: así PyInstaller no lo mete en todos los juegos."""
    try:
        return importlib.import_module("pymunk")
    except ModuleNotFoundError as error:
        if error.name != "pymunk":
            raise
        raise ModuleNotFoundError(
            'px.physics necesita pymunk. Instálalo con:\n    pip install "pypex-engine[physics]"', name="pymunk"
        ) from None


def _positive(name: str, value: object) -> float:
    number = _number(name, value)
    if number <= 0:
        raise ValueError(f"{name} debe ser mayor que 0; se recibió {value!r}.")
    return number


def _not_negative(name: str, value: object) -> float:
    number = _number(name, value)
    if number < 0:
        raise ValueError(f"{name} no puede ser negativo; se recibió {value!r}.")
    return number


class World:
    """Mundo creado con ``px.physics.new_world``."""

    def __init__(self, gravity_x: float, gravity_y: float) -> None:
        self._space = _pymunk().Space()
        self._space.gravity = (gravity_x, gravity_y)
        self._space.iterations = 30  # las pilas de cajas no tiemblan
        self._space.sleep_time_threshold = 0.5  # lo que está quieto se duerme y no cuesta
        self._pending = 0.0
        self._bodies: list[Body] = []
        self._shapes: dict[Any, Shape] = {}  # forma de pymunk → la nuestra
        self._begin: Callable | None = None
        self._end: Callable | None = None
        self._listening = False
        self._events: list[tuple[str, Shape, Shape]] = []
        self._touching: set[frozenset] = set()
        self._groups: dict[Any, int] = {}  # grupo del juego -> número de pymunk, desde 1

    def update(self, dt: float) -> None:
        """Avanza el mundo ``dt`` segundos en pasos fijos de 1/120 s; llámala en ``update``."""
        self._pending += _not_negative("dt", dt)
        steps = int(self._pending / STEP + 1e-9)
        self._pending = max(0.0, self._pending - steps * STEP)
        # Una fuerza dura este dt; se reparte entre los pasos, o espera al siguiente si no toca ninguno.
        pushed = []
        for body in self._bodies:
            if body._force != (0.0, 0.0):
                body._push = (body._push[0] + body._force[0] * dt, body._push[1] + body._force[1] * dt)
                body._force = (0.0, 0.0)
            if steps and body._push != (0.0, 0.0):
                pushed.append((body, (body._push[0] / (steps * STEP), body._push[1] / (steps * STEP))))
                body._push = (0.0, 0.0)
        self._tell()  # fines de choque de lo destruido fuera de update
        for _ in range(steps):
            for body, force in pushed:
                if not body._destroyed:
                    body._body.force = force
            self._space.step(STEP)
            self._tell()

    def set_callbacks(self, begin: Callable | None = None, end: Callable | None = None) -> None:
        """Funciones ``begin(a, b)`` y ``end(a, b)``: dos formas empiezan o dejan de tocarse."""
        for name, function in (("begin", begin), ("end", end)):
            if function is not None and not callable(function):
                raise TypeError(f"{name} debe ser una función con dos formas, {name}(a, b), o None; "
                                f"se recibió {function!r}.")
        self._begin, self._end = begin, end
        if not self._listening:
            self._listening = True
            self._space.on_collision(begin=self._listen("begin"), separate=self._listen("end"))

    def _listen(self, kind: str) -> Callable:
        # Se apunta y se avisa al acabar el paso: pymunk se traga los errores que
        # ocurren dentro de sus avisos, y el juego puede así destruir cuerpos sin cuidado.
        def note(arbiter: Any, space: Any, data: Any) -> None:
            a, b = (self._shapes.get(shape) for shape in arbiter.shapes)
            if a is not None and b is not None:
                self._events.append((kind, a, b))
        return note

    def _tell(self) -> None:
        while self._events:
            kind, a, b = self._events.pop(0)
            pair = frozenset((a, b))
            if kind == "begin":
                if a._owner._destroyed or b._owner._destroyed:
                    continue  # una moneda recogida por dos formas a la vez cuenta una vez
                self._touching.add(pair)
                if self._begin is not None:
                    self._begin(a, b)
            elif pair in self._touching:  # cada end tiene su begin
                self._touching.remove(pair)
                if self._end is not None:
                    self._end(a, b)

    def _group(self, group: Any) -> int:
        """Número de pymunk para un grupo; 0 si no hay grupo."""
        if group is None:
            return 0
        try:
            return self._groups.setdefault(group, len(self._groups) + 1)
        except TypeError:
            raise TypeError(f"group debe ser un nombre o un número, como 'motos'; se recibió {group!r}.") from None

    def get_bodies(self) -> list[Body]:
        """Los cuerpos del mundo, en el orden en que se crearon."""
        return list(self._bodies)

    def raycast(self, x1: float, y1: float, x2: float, y2: float, *, ignore_group: Any = None) -> tuple[Shape, float, float, float, float] | None:
        """Primer impacto, sin sensores ni formas de ``ignore_group``."""
        start, stop = (_number("x1", x1), _number("y1", y1)), (_number("x2", x2), _number("y2", y2))
        if ignore_group is not None:
            self._group(ignore_group)  # valida el mismo tipo que group= al crear formas
        hits = [hit for hit in self._space.segment_query(start, stop, 0, _pymunk().ShapeFilter())
                if hit.shape in self._shapes and not hit.shape.sensor
                and (ignore_group is None or self._shapes[hit.shape].group != ignore_group)]
        if not hits:
            return None
        hit = min(hits, key=lambda hit: hit.alpha)
        return self._shapes[hit.shape], hit.point.x, hit.point.y, hit.normal.x, hit.normal.y

    def query_point(self, x: float, y: float) -> list[Shape]:
        """Las formas que contienen el punto, sensores incluidos."""
        hits = self._space.point_query((_number("x", x), _number("y", y)), 0, _pymunk().ShapeFilter())
        return [self._shapes[hit.shape] for hit in hits if hit.shape in self._shapes]

    def get_space(self) -> Any:
        """El ``pymunk.Space`` del mundo, para lo que PyPex no cubre."""
        return self._space

    def __repr__(self) -> str:
        return f"World({len(self._bodies)} cuerpos)"


class Body:
    """Cuerpo creado con ``px.physics.new_body``. Su forma la ponen ``new_circle``, ``new_rectangle``…"""

    def __init__(self, world: World, x: float, y: float, kind: str) -> None:
        pymunk = _pymunk()
        self._world = world
        self._kind = kind
        self._destroyed = False
        self._force = self._push = (0.0, 0.0)
        # Masa 1 hasta que tenga formas; después la calcula pymunk con su densidad.
        self._body = pymunk.Body(1, 1, body_type={
            "dynamic": pymunk.Body.DYNAMIC, "static": pymunk.Body.STATIC, "kinematic": pymunk.Body.KINEMATIC}[kind])
        self._body.position = (x, y)
        world._space.add(self._body)
        world._bodies.append(self)

    def _moved(self) -> None:
        if self._destroyed:
            return
        self._world._space.reindex_shapes_for_body(self._body)
        if self._kind != "dynamic":  # lo que dormía encima debe enterarse
            for body in self._world._bodies:
                if body._body.is_sleeping:
                    body._body.activate()

    def get_position(self) -> tuple[float, float]:
        """Posición del cuerpo, ``(x, y)``: el centro de sus círculos y rectángulos."""
        return self._body.position.x, self._body.position.y

    def set_position(self, x: float, y: float) -> None:
        """Lo lleva de golpe a ``(x, y)``, sin chocar por el camino."""
        self._body.position = (_number("x", x), _number("y", y))
        self._moved()

    def get_angle(self) -> float:
        """Giro en radianes, para ``px.graphics.draw(..., angle=)``."""
        return self._body.angle

    def set_angle(self, angle: float) -> None:
        self._body.angle = _number("angle", angle)
        self._moved()

    def get_velocity(self) -> tuple[float, float]:
        """Velocidad ``(vx, vy)`` en píxeles por segundo."""
        return self._body.velocity.x, self._body.velocity.y

    def set_velocity(self, vx: float, vy: float) -> None:
        self._body.velocity = (_number("vx", vx), _number("vy", vy))

    def get_angular_velocity(self) -> float:
        """Velocidad de giro en radianes por segundo."""
        return self._body.angular_velocity

    def set_angular_velocity(self, speed: float) -> None:
        self._body.angular_velocity = _number("speed", speed)

    def get_mass(self) -> float:
        """Masa: la suma de área por densidad de sus formas. Infinita si no es ``"dynamic"``."""
        return self._body.mass if self._kind == "dynamic" else math.inf

    def apply_impulse(self, ix: float, iy: float, x: float | None = None, y: float | None = None) -> None:
        """Golpe instantáneo: cambia la velocidad en ``impulso / masa``.

        Con ``x`` e ``y`` (un punto del mundo), el golpe también lo hace girar.
        """
        if (x is None) != (y is None):
            raise TypeError("apply_impulse necesita x e y, o ninguno de los dos.")
        impulse = (_number("ix", ix), _number("iy", iy))
        point = self._body.local_to_world(self._body.center_of_gravity) if x is None else (
            _number("x", x), _number("y", y))
        if self._kind == "dynamic":
            self._body.apply_impulse_at_world_point(impulse, point)

    def apply_force(self, fx: float, fy: float) -> None:
        """Empuje continuo en el centro: llámala en cada ``update``, antes de ``world.update(dt)``."""
        fx, fy = _number("fx", fx), _number("fy", fy)
        if self._kind == "dynamic":
            self._force = (self._force[0] + fx, self._force[1] + fy)

    def get_body(self) -> Any:
        """El ``pymunk.Body``, para lo que PyPex no cubre."""
        return self._body

    def is_destroyed(self) -> bool:
        return self._destroyed

    def destroy(self) -> None:
        """Lo quita del mundo con sus formas y uniones. Repetirla no hace nada."""
        if self._destroyed:
            return
        self._destroyed = True
        space, shapes = self._world._space, list(self._body.shapes)
        # pymunk deja en body.constraints las uniones que ya se quitaron.
        joints = self._body.constraints & set(space.constraints)
        space.remove(*joints, *shapes, self._body)
        for shape in shapes:
            self._world._shapes.pop(shape, None)
        self._world._bodies.remove(self)

    def __repr__(self) -> str:
        x, y = self.get_position()
        return f"Body({self._kind}, {x:.1f}, {y:.1f}{', destruido' if self._destroyed else ''})"


class Shape:
    """Forma de un cuerpo. ``data`` es del juego: un nombre, un número o lo que quieras.

    Desde 0.13 (D-076), las formas con el mismo ``group`` no chocan entre sí.
    """

    def __init__(self, body: Body, make: Callable[[Any], Any], density: float, friction: float | None,
                 restitution: float | None, sensor: bool, data: Any, group: Any = None) -> None:
        # pymunk multiplica los valores de las dos formas: con 1 en lo fijo, decide lo que se mueve.
        fixed = body._kind != "dynamic"
        friction = (1.0 if fixed else 0.7) if friction is None else _not_negative("friction", friction)
        restitution = (1.0 if fixed else 0.0) if restitution is None else _not_negative("restitution", restitution)
        density = _positive("density", density)
        if not isinstance(sensor, bool):
            raise TypeError(f"sensor debe ser True o False, no {sensor!r}.")
        number = body._world._group(group)
        shape = make(body._body)  # al final: pymunk la une al cuerpo al crearla
        if number:
            shape.filter = _pymunk().ShapeFilter(group=number)
        shape.friction, shape.elasticity, shape.sensor = friction, restitution, sensor
        if not fixed:
            shape.density = density
        self.data, self.group = data, group
        self._owner = body
        self._shape = shape
        body._world._space.add(shape)
        body._world._shapes[shape] = self

    def get_body(self) -> Body:
        """El cuerpo al que pertenece."""
        return self._owner

    def __repr__(self) -> str:
        return f"Shape({type(self._shape).__name__}, data={self.data!r})"


class Joint:
    """Unión creada con ``new_rope_joint`` o ``new_spring_joint``."""

    def __init__(self, space: Any, constraint: Any) -> None:
        constraint.collide_bodies = False
        self._space = space
        self._constraint = constraint
        self._space.add(constraint)

    def destroy(self) -> None:
        """Suelta los dos cuerpos. Repetirla no hace nada."""
        if self._constraint in self._space.constraints:
            self._space.remove(self._constraint)


class RevoluteJoint(Joint):
    """Bisagra creada con ``new_revolute_joint``."""

    _motor: Joint | None = None

    def set_motor(self, speed: float, torque: float | None = None) -> None:
        """Hace girar ``b`` respecto a ``a`` a ``speed`` radianes por segundo (desde 0.12, D-075).

        ``torque`` es la fuerza de giro máxima; sin ella, la que haga falta.
        Con ``torque=0`` gira libre.
        """
        speed = _number("speed", speed)
        torque = math.inf if torque is None else _not_negative("torque", torque)
        if self._constraint not in self._space.constraints:
            raise ValueError("La unión ya no existe: se destruyó, o se destruyó uno de sus cuerpos.")
        if self._motor is None:
            self._motor = Joint(self._space, _pymunk().SimpleMotor(self._constraint.a, self._constraint.b, 0))
        self._motor._constraint.rate = -speed  # en pymunk, positivo gira a al revés que b
        self._motor._constraint.max_force = torque

    def destroy(self) -> None:
        """Suelta los dos cuerpos y para el motor. Repetirla no hace nada."""
        if self._motor is not None:
            self._motor.destroy()
        super().destroy()


def _world(world: object) -> World:
    if not isinstance(world, World):
        raise TypeError(f"Se esperaba un mundo de px.physics.new_world; se recibió {world!r}.")
    return world


def _alive(body: object) -> Body:
    if not isinstance(body, Body):
        raise TypeError(f"Se esperaba un cuerpo de px.physics.new_body; se recibió {body!r}.")
    if body._destroyed:
        raise ValueError("El cuerpo ya se destruyó con destroy().")
    return body


def new_world(gravity_x: float = 0, gravity_y: float = 0) -> World:
    """Mundo vacío. Gravedad en píxeles por segundo²; 900 hacia abajo da una caída natural."""
    return World(_number("gravity_x", gravity_x), _number("gravity_y", gravity_y))


def new_body(world: World, x: float, y: float, kind: str = "dynamic") -> Body:
    """Cuerpo en ``(x, y)``.

    ``"dynamic"`` cae y choca, ``"static"`` no se mueve y ``"kinematic"``
    sigue su velocidad sin que nada lo empuje (plataformas).
    """
    _world(world)
    if not isinstance(kind, str):
        raise TypeError(f"kind es texto, no {type(kind).__name__}.")
    if kind not in KINDS:
        raise ValueError(f"Tipo de cuerpo desconocido: {kind!r}; usa 'dynamic', 'static' o 'kinematic'.")
    return Body(world, _number("x", x), _number("y", y), kind)


def new_circle(body: Body, radius: float, *, density: float = 1, friction: float | None = None,
               restitution: float | None = None, sensor: bool = False, data: Any = None,
               group: Any = None) -> Shape:
    """Círculo centrado en el cuerpo."""
    radius = _positive("radius", radius)
    return Shape(_alive(body), lambda raw: _pymunk().Circle(raw, radius),
                 density, friction, restitution, sensor, data, group)


def new_rectangle(body: Body, width: float, height: float, *, density: float = 1, friction: float | None = None,
                  restitution: float | None = None, sensor: bool = False, data: Any = None,
                  group: Any = None) -> Shape:
    """Rectángulo centrado en el cuerpo."""
    size = (_positive("width", width), _positive("height", height))
    return Shape(_alive(body), lambda raw: _pymunk().Poly.create_box(raw, size),
                 density, friction, restitution, sensor, data, group)


def new_polygon(body: Body, vertices: list, *, density: float = 1, friction: float | None = None,
                restitution: float | None = None, sensor: bool = False, data: Any = None,
                group: Any = None) -> Shape:
    """Polígono convexo; ``vertices`` como en ``px.graphics.polygon``, medidos desde el cuerpo."""
    points = _vertices("new_polygon", vertices, 3)
    _check_convex(points)
    return Shape(_alive(body), lambda raw: _pymunk().Poly(raw, points),
                 density, friction, restitution, sensor, data, group)


def _check_convex(points: list[tuple[float, float]]) -> None:
    """pymunk rellenaría los huecos sin avisar: mejor decirlo."""
    turns, total = set(), 0.0
    for i, (x, y) in enumerate(points):
        x1, y1 = points[i - 1]
        x2, y2 = points[(i + 1) % len(points)]
        ax, ay, bx, by = x - x1, y - y1, x2 - x, y2 - y
        cross, dot = ax * by - ay * bx, ax * bx + ay * by
        if abs(cross) > 1e-9:
            turns.add(cross > 0)
        total += math.atan2(cross, dot)
    if not turns:
        raise ValueError("new_polygon: los puntos están en línea y no encierran nada.")
    if len(turns) > 1 or abs(total) > 2 * math.pi + 1e-6:
        raise ValueError("new_polygon solo admite polígonos convexos, sin entrantes ni cruces. "
                         "Haz la figura con varios: un cuerpo puede tener muchas formas.")


def new_edge(world: World | Body, x1: float, y1: float, x2: float, y2: float, *, friction: float | None = None,
             restitution: float | None = None, sensor: bool = False, data: Any = None,
             group: Any = None) -> Shape:
    """Línea fija: suelo, pared o rampa.

    Con un mundo, en coordenadas del juego. Con un cuerpo ``"static"`` o
    ``"kinematic"``, medida desde él y se mueve con él.
    """
    start, stop = (_number("x1", x1), _number("y1", y1)), (_number("x2", x2), _number("y2", y2))
    if start == stop:
        raise ValueError("new_edge necesita dos puntos distintos.")
    if isinstance(world, World):
        body = Body(world, 0.0, 0.0, "static")
    else:
        body = _alive(world)
        if body._kind == "dynamic":
            raise ValueError("new_edge no sirve para un cuerpo 'dynamic': una línea no tiene masa. "
                             "Usa new_rectangle con poca altura.")
    try:
        return Shape(body, lambda raw: _pymunk().Segment(raw, start, stop, 0),
                     1, friction, restitution, sensor, data, group)
    except (TypeError, ValueError):
        if isinstance(world, World):
            body.destroy()
        raise


def _pair(a: object, b: object) -> tuple[World, Any, Any]:
    """Los dos extremos de una unión; ``a`` puede ser el mundo, para colgar de un punto fijo."""
    second = _alive(b)
    if isinstance(a, World):
        world, first = a, a._space.static_body
    else:
        world, first = _alive(a)._world, a._body
    if world is not second._world:
        raise ValueError("Los dos cuerpos deben ser del mismo mundo.")
    if first is second._body:
        raise ValueError("Una unión necesita dos cuerpos distintos.")
    if second._kind != "dynamic" and (isinstance(a, World) or a._kind != "dynamic"):
        raise ValueError("Una unión necesita al menos un cuerpo 'dynamic'.")
    return world, first, second._body


def new_revolute_joint(a: World | Body, b: Body, x: float, y: float) -> RevoluteJoint:
    """Bisagra en el punto ``(x, y)``: los dos cuerpos giran alrededor. ``a`` puede ser el mundo."""
    world, first, second = _pair(a, b)
    return RevoluteJoint(world._space, _pymunk().PivotJoint(first, second, (_number("x", x), _number("y", y))))


def new_rope_joint(a: World | Body, b: Body, x1: float, y1: float, x2: float, y2: float, length: float) -> Joint:
    """Cuerda de ``(x1, y1)`` en ``a`` a ``(x2, y2)`` en ``b``: no deja que se alejen más de ``length``."""
    world, first, second = _pair(a, b)
    start = first.world_to_local((_number("x1", x1), _number("y1", y1)))
    stop = second.world_to_local((_number("x2", x2), _number("y2", y2)))
    return Joint(world._space, _pymunk().SlideJoint(first, second, start, stop, 0, _positive("length", length)))


def new_spring_joint(a: World | Body, b: Body, x1: float, y1: float, x2: float, y2: float, *,
                     length: float | None = None, frequency: float = 4, damping: float = 0.5) -> Joint:
    """Muelle de ``(x1, y1)`` en ``a`` a ``(x2, y2)`` en ``b`` (desde 0.12, D-075).

    ``length`` es su largo en reposo; sin él, el que tiene al crearlo.
    ``frequency``, cuántas veces oscila por segundo: más es más duro.
    ``damping``, cuánto se frena: 0 oscila siempre y 1 vuelve sin pasarse.
    Los dos valen lo mismo con cuerpos ligeros o pesados; se calculan con la
    masa del momento, así que pon antes las formas.
    """
    world, first, second = _pair(a, b)
    start, stop = (_number("x1", x1), _number("y1", y1)), (_number("x2", x2), _number("y2", y2))
    length = math.dist(start, stop) if length is None else _not_negative("length", length)
    frequency = _positive("frequency", frequency)
    if frequency > MAX_FREQUENCY:
        raise ValueError(f"frequency llega hasta {MAX_FREQUENCY}; se recibió {frequency:g}.")
    damping = _not_negative("damping", damping)
    # Masa que mueve el muelle: la de los dos cuerpos juntos, sin contar lo fijo.
    mass = 1 / sum(1 / body.mass for body in (first, second) if body.body_type == _pymunk().Body.DYNAMIC)
    turn = 2 * math.pi * frequency
    return Joint(world._space, _pymunk().DampedSpring(
        first, second, first.world_to_local(start), second.world_to_local(stop),
        length, mass * turn * turn, 2 * damping * mass * turn))


def debug_draw(world: World) -> None:
    """Dibuja el contorno de todas las formas con el color actual, para ver qué choca."""
    for shape in _world(world)._shapes.values():
        raw, body = shape._shape, shape._owner._body
        if hasattr(raw, "get_vertices"):
            graphics.polygon("line", [tuple(body.local_to_world(v)) for v in raw.get_vertices()])
        elif hasattr(raw, "a"):
            graphics.line(*body.local_to_world(raw.a), *body.local_to_world(raw.b))
        else:
            graphics.circle("line", *body.position, raw.radius)
            graphics.line(*body.position, *body.local_to_world((raw.radius, 0)))
