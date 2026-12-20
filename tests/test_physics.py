# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""``px.physics`` (desde 0.11, D-060 y D-072). Solo con el extra ``[physics]``, salvo las dos primeras."""

import importlib
import math
import subprocess
import sys

import pytest

import pypex as px
from pypex import physics


def test_importing_pypex_does_not_load_pymunk():
    code = "import sys, pypex; sys.exit('pymunk' in sys.modules)"
    assert subprocess.run([sys.executable, "-c", code]).returncode == 0


def test_without_pymunk_it_says_how_to_install_it(monkeypatch):
    def missing(name):
        raise ModuleNotFoundError(f"No module named {name!r}", name=name)
    monkeypatch.setattr(importlib, "import_module", missing)
    with pytest.raises(ModuleNotFoundError, match=r'pip install "pypex-engine\[physics\]"'):
        px.physics.new_world()


@pytest.fixture
def world():
    pytest.importorskip("pymunk")
    return px.physics.new_world(gravity_y=900)


def run(world, seconds, dt=1 / 60):
    for _ in range(round(seconds / dt)):
        world.update(dt)


def ball(world, x, y, radius=20, **options):
    body = px.physics.new_body(world, x, y)
    px.physics.new_circle(body, radius, **options)
    return body


def test_a_ball_falls_bounces_and_rests_on_an_edge(world):
    px.physics.new_edge(world, 0, 440, 640, 440)
    body = ball(world, 320, 50, restitution=0.8)
    heights = []
    for _ in range(240):
        world.update(1 / 60)
        heights.append(body.get_position()[1])
    floor = heights.index(max(heights[:80]))
    # Cae 370 px y, con 0,8 de rebote, sube 370 × 0,8²: el suelo no le quita rebote.
    assert 420 - min(heights[floor:]) == pytest.approx(370 * 0.64, rel=0.08)
    run(world, 12)
    assert body.get_position()[1] == pytest.approx(420, abs=1)


def test_a_pile_of_boxes_stays_still(world):
    px.physics.new_edge(world, 0, 400, 640, 400)
    boxes = []
    for i in range(6):
        boxes.append(px.physics.new_body(world, 300, 380 - 40 * i))
        px.physics.new_rectangle(boxes[-1], 40, 40)
    run(world, 5)
    for i, box in enumerate(boxes):
        assert box.get_position() == pytest.approx((300, 380 - 40 * i), abs=2)


def test_the_result_does_not_depend_on_the_frame_rate_and_repeats(world):
    def simulate(dt):
        other = px.physics.new_world(gravity_y=900)
        px.physics.new_edge(other, 0, 400, 640, 450)
        body = ball(other, 100, 100, restitution=0.5)
        for _ in range(round(2 / dt)):
            body.apply_force(200 * body.get_mass(), 0)
            other.update(dt)
        return body.get_position()
    assert simulate(1 / 60) == simulate(1 / 60)
    assert simulate(1 / 60) == pytest.approx(simulate(1 / 30), abs=1)
    assert simulate(1 / 60) == pytest.approx(simulate(1 / 240), abs=6)  # más fotogramas que pasos


def test_force_and_impulse_use_the_mass(world):
    world = px.physics.new_world()
    body = ball(world, 0, 0, radius=10, density=2)
    assert body.get_mass() == pytest.approx(2 * math.pi * 100)
    body.apply_impulse(50 * body.get_mass(), 0)
    assert body.get_velocity() == pytest.approx((50, 0))
    for _ in range(144):  # un segundo a 144 fotogramas: más que pasos hay
        body.apply_force(0, 100 * body.get_mass())
        world.update(1 / 144)
    assert body.get_velocity() == pytest.approx((50, 100), abs=1)
    body.apply_impulse(0, body.get_mass(), body.get_position()[0] + 10, body.get_position()[1])
    assert body.get_angular_velocity() > 0


def test_a_sensor_tells_but_does_not_push_and_each_end_has_its_begin(world):
    log = []
    coin = px.physics.new_body(world, 100, 200, "static")
    px.physics.new_circle(coin, 30, sensor=True, data="moneda")
    body = ball(world, 100, 50, data="bola")
    world.set_callbacks(begin=lambda a, b: log.append(("begin", {a.data, b.data})),
                        end=lambda a, b: log.append(("end", {a.data, b.data})))
    run(world, 1)
    assert log == [("begin", {"moneda", "bola"}), ("end", {"moneda", "bola"})]
    assert body.get_position()[1] == pytest.approx(50 + 450, abs=8)


def test_a_coin_touched_by_two_shapes_is_collected_once(world):
    coin = px.physics.new_body(world, 100, 200, "static")
    px.physics.new_circle(coin, 30, sensor=True, data="moneda")
    hero = ball(world, 100, 50)
    px.physics.new_circle(hero, 20)
    taken, ended = [], []

    def begin(a, b):
        shape = a if a.data == "moneda" else b
        taken.append(shape.data)
        shape.get_body().destroy()

    world.set_callbacks(begin=begin, end=lambda a, b: ended.append(1))
    run(world, 1)
    assert taken == ["moneda"] and ended == [1] and coin.is_destroyed()
    coin.destroy()  # repetirla no hace nada
    assert world.get_bodies() == [hero]


def test_an_error_in_a_callback_reaches_the_game(world):
    px.physics.new_edge(world, 0, 100, 200, 100)
    ball(world, 100, 50)

    def begin(a, b):
        raise KeyError("fallo del juego")

    world.set_callbacks(begin=begin)
    with pytest.raises(KeyError, match="fallo del juego"):
        run(world, 1)


@pytest.mark.parametrize("change", ["mover", "destruir"])
def test_what_sleeps_on_a_platform_falls_when_it_goes(world, change):
    platform = px.physics.new_body(world, 100, 100, "static")
    px.physics.new_rectangle(platform, 200, 20)
    body = ball(world, 100, 70)
    run(world, 2)
    assert body.get_body().is_sleeping and body.get_position()[1] == pytest.approx(70, abs=1)
    platform.set_position(900, 100) if change == "mover" else platform.destroy()
    run(world, 0.5)
    assert body.get_position()[1] > 150


def test_a_kinematic_platform_carries_a_box(world):
    platform = px.physics.new_body(world, 100, 100, "kinematic")
    px.physics.new_rectangle(platform, 200, 20)
    box = px.physics.new_body(world, 100, 70)
    px.physics.new_rectangle(box, 40, 40)
    run(world, 2)
    platform.set_velocity(50, 0)
    run(world, 2)
    assert platform.get_position() == pytest.approx((200, 100))
    assert box.get_position()[0] == pytest.approx(200, abs=6)


def test_raycast_gives_the_first_solid_shape_and_query_point_all(world):
    for x, sensor in ((100, True), (300, False), (200, False)):
        body = px.physics.new_body(world, x, 0, "static")
        px.physics.new_circle(body, 20, sensor=sensor, data=x)
    shape, x, y, nx, ny = world.raycast(0, 0, 400, 0)
    assert (shape.data, x, y, nx, ny) == (200, pytest.approx(180), 0, pytest.approx(-1), 0)
    assert world.raycast(0, 100, 400, 100) is None
    assert [shape.data for shape in world.query_point(105, 5)] == [100]
    assert world.query_point(150, 0) == []


def test_joints_hold_until_destroyed(world):
    hinge = ball(world, 200, 100)
    joint = px.physics.new_revolute_joint(world, hinge, 100, 100)
    hung = ball(world, 500, 150)
    px.physics.new_rope_joint(world, hung, 500, 100, 500, 150, 120)
    run(world, 3)
    assert math.dist(hinge.get_position(), (100, 100)) == pytest.approx(100, abs=2)
    assert hung.get_position() == pytest.approx((500, 220), abs=2)
    joint.destroy()
    joint.destroy()
    run(world, 2)
    assert hinge.get_position()[1] > 600
    hung.destroy()  # se lleva su cuerda
    assert not world.get_space().constraints


@pytest.mark.parametrize("density", [0.1, 1, 50])
def test_a_spring_bounces_at_its_frequency_with_any_mass(density):
    world = px.physics.new_world()
    body = ball(world, 100, 100, density=density)
    px.physics.new_spring_joint(world, body, 100, 0, 100, 100, length=80, frequency=2, damping=0)
    heights = []
    for _ in range(240):  # 2 segundos
        world.update(1 / 120)
        heights.append(body.get_position()[1])
    assert (min(heights), max(heights)) == pytest.approx((60, 100), abs=2)  # ±20 alrededor de 80
    crossings = sum(a > 80 >= b for a, b in zip(heights, heights[1:]))
    assert crossings == 4  # dos veces por segundo


def test_a_damped_spring_holds_the_weight_without_overshooting(world):
    body = ball(world, 100, 100)
    px.physics.new_spring_joint(world, body, 100, 0, 100, 100, frequency=3, damping=1)
    lowest = 0
    for _ in range(180):
        world.update(1 / 60)
        lowest = max(lowest, body.get_position()[1])
    sag = 900 / (2 * math.pi * 3) ** 2  # lo que cede: gravedad / (2π·frecuencia)²
    assert body.get_position()[1] == pytest.approx(100 + sag, abs=0.5)
    assert lowest == pytest.approx(100 + sag, abs=0.5)


def test_two_bodies_on_a_spring_bounce_at_its_frequency():
    world = px.physics.new_world()
    light, heavy = ball(world, 0, 0, radius=5), ball(world, 100, 0, radius=30)
    px.physics.new_spring_joint(light, heavy, 0, 0, 100, 0, length=90, frequency=3, damping=0)
    gaps = []
    for _ in range(240):
        world.update(1 / 120)
        gaps.append(heavy.get_position()[0] - light.get_position()[0])
    assert sum(a > 90 >= b for a, b in zip(gaps, gaps[1:])) == 6


def test_a_motor_turns_the_second_body_up_to_its_torque():
    world = px.physics.new_world()
    wheel = ball(world, 100, 100)
    joint = px.physics.new_revolute_joint(world, wheel, 100, 100)
    joint.set_motor(5)
    run(world, 0.5)
    assert wheel.get_angular_velocity() == pytest.approx(5, abs=0.01)  # positivo, como los relojes
    inertia = wheel.get_mass() * 20 * 20 / 2
    joint.set_motor(1000, torque=inertia * 10)  # acelera 10 rad/s por segundo
    run(world, 1)
    assert wheel.get_angular_velocity() == pytest.approx(15, abs=0.2)
    joint.set_motor(0, torque=0)  # sin fuerza: gira libre
    run(world, 1)
    assert wheel.get_angular_velocity() == pytest.approx(15, abs=0.2)
    joint.set_motor(0)  # freno
    run(world, 0.1)
    assert wheel.get_angular_velocity() == pytest.approx(0, abs=0.01)
    joint.destroy()
    assert not world.get_space().constraints
    with pytest.raises(ValueError, match="ya no existe"):
        joint.set_motor(1)


def test_a_driven_wheel_moves_a_cart(world):
    px.physics.new_edge(world, 0, 400, 5000, 400)
    cart = px.physics.new_body(world, 200, 370)
    px.physics.new_rectangle(cart, 80, 16)
    motors = []
    for x in (170, 230):
        wheel = ball(world, x, 384, radius=16, friction=1)
        motors.append(px.physics.new_revolute_joint(cart, wheel, x, 384))
    for joint in motors:
        joint.set_motor(10, torque=cart.get_mass() * 300 * 16)
    run(world, 3)
    assert cart.get_velocity()[0] == pytest.approx(160, abs=6)  # 10 rad/s × 16 px, hacia la derecha
    assert abs(cart.get_angle()) < 0.1
    motors[0].destroy()
    cart.destroy()  # se lleva la otra bisagra y su motor
    assert not world.get_space().constraints


def test_a_joint_can_be_destroyed_before_its_body(world):
    """En 0.11 cerraba el juego con AssertionError de pymunk."""
    body = ball(world, 0, 0)
    px.physics.new_rope_joint(world, body, 0, 0, 0, 0, 50).destroy()
    body.destroy()
    assert world.get_bodies() == []


def test_shapes_in_the_same_group_go_through_each_other(world):
    px.physics.new_edge(world, 0, 200, 400, 200, group="motos")  # el grupo no quita el suelo a los demás
    stacked = [ball(world, 100, 100 - 50 * i, group="motos") for i in range(2)]
    alone = ball(world, 100, 0)
    run(world, 2)
    assert stacked[0].get_position()[1] > 300 and stacked[1].get_position()[1] > 300  # el suelo también es del grupo
    assert alone.get_position()[1] == pytest.approx(180, abs=1)
    other = px.physics.new_world()
    assert other._group("otro") == 1 and world._group("motos") == 1  # los números son de cada mundo


def test_a_group_shape_is_still_seen_by_rays_and_sensors(world):
    body = px.physics.new_body(world, 100, 100, "static")
    shape = px.physics.new_circle(body, 20, group=3, data="diana")
    assert shape.group == 3 and world.raycast(0, 100, 200, 100)[0] is shape
    seen = []
    world.set_callbacks(begin=lambda a, b: seen.append({a.data, b.data}))
    goal = px.physics.new_body(world, 100, 300, "static")
    px.physics.new_circle(goal, 30, sensor=True, data="meta", group=3)
    ball(world, 100, 180, radius=5, data="bola")
    run(world, 1)
    assert {"bola", "meta"} in seen


def test_raycast_can_ignore_a_group_without_hiding_other_shapes(world):
    near = px.physics.new_circle(px.physics.new_body(world, 80, 100, "static"), 20, group="moto")
    far = px.physics.new_circle(px.physics.new_body(world, 150, 100, "static"), 20)
    assert world.raycast(0, 100, 200, 100)[0] is near
    assert world.raycast(0, 100, 200, 100, ignore_group="moto")[0] is far
    with pytest.raises(TypeError, match="group"):
        world.raycast(0, 100, 200, 100, ignore_group=[])


def test_a_group_must_be_a_name_or_a_number(world):
    with pytest.raises(TypeError, match="group"):
        ball(world, 0, 0, group=["motos"])
    assert world.get_bodies()[-1].get_body().shapes == set()  # sin forma a medias


def test_a_body_without_shapes_is_allowed(world):
    body = px.physics.new_body(world, 0, 0)
    run(world, 0.5)
    assert body.get_position()[1] > 100


def test_debug_draw_paints_every_kind_of_shape(canvas, world):
    px.physics.new_edge(world, 0, 5, 20, 5)
    ball(world, 40, 20, radius=10)
    box = px.physics.new_body(world, 20, 40, "static")
    px.physics.new_polygon(box, [(-8, 8), (8, 8), (0, -8)])
    px.graphics.set_color(1, 1, 1)
    px.physics.debug_draw(world)
    for point in ((10, 5), (40, 10), (45, 20), (20, 48)):
        assert canvas.get_at(point)[:3] == (255, 255, 255), point


def test_wrong_calls_explain_themselves(world):
    body = px.physics.new_body(world, 0, 0)
    gone = px.physics.new_body(world, 0, 0)
    gone.destroy()
    p = px.physics
    count = len(world.get_bodies())
    for call, error, text in [
        (lambda: p.new_world("1"), TypeError, "gravity_x"),
        (lambda: p.new_world(0, math.inf), ValueError, "gravity_y"),
        (lambda: p.new_body(None, 0, 0), TypeError, "new_world"),
        (lambda: p.new_body(world, 0, 0, 3), TypeError, "kind"),
        (lambda: p.new_body(world, 0, 0, "fijo"), ValueError, "desconocido"),
        (lambda: p.new_circle(world, 5), TypeError, "new_body"),
        (lambda: p.new_circle(gone, 5), ValueError, "destruyó"),
        (lambda: p.new_circle(body, 0), ValueError, "radius"),
        (lambda: p.new_circle(body, 5, density=-1), ValueError, "density"),
        (lambda: p.new_circle(body, 5, friction="x"), TypeError, "friction"),
        (lambda: p.new_circle(body, 5, sensor=1), TypeError, "sensor"),
        (lambda: p.new_rectangle(body, 5, -5), ValueError, "height"),
        (lambda: p.new_polygon(body, [(0, 0), (10, 0), (2, 2), (0, 10)]), ValueError, "convexos"),
        (lambda: p.new_polygon(body, [(0, 0), (5, 0), (10, 0)]), ValueError, "línea"),
        (lambda: p.new_edge(body, 0, 0, 5, 5), ValueError, "dynamic"),
        (lambda: p.new_edge(world, 5, 5, 5, 5), ValueError, "distintos"),
        (lambda: p.new_edge(world, 0, 0, 5, 5, friction=-1), ValueError, "friction"),
        (lambda: p.new_revolute_joint(body, body, 0, 0), ValueError, "distintos"),
        (lambda: p.new_rope_joint(world, body, 0, 0, 0, 0, 0), ValueError, "length"),
        (lambda: p.new_revolute_joint(p.new_world(), body, 0, 0), ValueError, "mismo mundo"),
        (lambda: p.new_spring_joint(world, body, 0, 0, 0, 9, frequency=0), ValueError, "frequency"),
        (lambda: p.new_spring_joint(world, body, 0, 0, 0, 9, frequency=31), ValueError, "hasta 30"),
        (lambda: p.new_spring_joint(world, body, 0, 0, 0, 9, damping=-1), ValueError, "damping"),
        (lambda: p.new_spring_joint(world, body, 0, 0, 0, 9, length="9"), TypeError, "length"),
        (lambda: p.new_revolute_joint(world, body, 0, 0).set_motor("1"), TypeError, "speed"),
        (lambda: p.new_revolute_joint(world, body, 0, 0).set_motor(1, -1), ValueError, "torque"),
        (lambda: world.update(-1), ValueError, "dt"),
        (lambda: world.set_callbacks(begin=3), TypeError, "begin"),
        (lambda: body.apply_impulse(0, 1, 5), TypeError, "x e y"),
        (lambda: p.debug_draw(body), TypeError, "new_world"),
    ]:
        with pytest.raises(error, match=text):
            call()
    assert len(world.get_bodies()) == count  # una línea mal hecha no deja un cuerpo suelto
    assert not body.get_body().shapes


def test_the_public_names():
    assert "physics" in px.__all__
    assert set(physics.__all__) == {
        "debug_draw", "new_body", "new_circle", "new_edge", "new_polygon", "new_rectangle",
        "new_revolute_joint", "new_rope_joint", "new_spring_joint", "new_world"}
