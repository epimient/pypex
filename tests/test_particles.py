# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Partículas: emitir, mover, desvanecer, dibujar y límites."""

import math
import random
import time

import pygame
import pytest

from pypex import graphics


@pytest.fixture(autouse=True)
def fixed_random():
    random.seed(7)


def pixel(surface, x, y):
    return tuple(surface.get_at((x, y)))[:3]


def test_emit_update_and_life():
    system = graphics.new_particle_system(life=0.5, speed=0)
    system.emit(10, 50, 40)
    assert system.count() == 10
    system.update(0.3)
    assert system.count() == 10
    system.update(0.3)
    assert system.count() == 0          # vivieron 0,5 s


def test_direction_speed_and_gravity():
    right = graphics.new_particle_system(speed=100, direction=0, life=10)
    right.emit(1, 0, 0)
    right.update(0.5)
    x, y = right._particles[0][:2]
    assert (round(x), round(y)) == (50, 0)

    falling = graphics.new_particle_system(speed=0, gravity=200, life=10)
    falling.emit(1, 0, 0)
    for _ in range(10):
        falling.update(0.1)
    assert 100 <= falling._particles[0][1] <= 120   # ≈ ½·200·1² = 100


def test_spread_stays_inside_the_ranges():
    system = graphics.new_particle_system(speed=(60, 180), direction=(180, 270), life=10)
    system.emit(200, 0, 0)
    for _x, _y, vx, vy, *_ in system._particles:
        speed = math.hypot(vx, vy)
        assert 60 - 1e-9 <= speed <= 180 + 1e-9
        assert vx <= 1e-9 and vy <= 1e-9          # entre izquierda (180°) y arriba (270°)


def test_limit_and_clear():
    system = graphics.new_particle_system(limit=50)
    system.emit(40, 0, 0)
    system.emit(40, 0, 0)
    assert system.count() == 50
    system.clear()
    assert system.count() == 0


def test_draw_uses_colors_fades_and_follows_the_camera(canvas):
    system = graphics.new_particle_system(colors=[(1, 0, 0)], speed=0, size=4, life=1.0)
    system.emit(1, 20, 20)
    graphics.translate(10, 0)
    graphics.draw(system)
    assert pixel(canvas, 30, 20) == (255, 0, 0)          # opaca al nacer, desplazada
    graphics.clear()
    system.update(0.75)
    graphics.draw(system)
    assert 40 <= pixel(canvas, 30, 20)[0] <= 90          # a 3/4 de su vida, casi transparente
    graphics.clear()
    graphics.draw(system, 5, 0)                           # (x, y) desplaza el sistema
    assert pixel(canvas, 35, 20)[0] > 0 and pixel(canvas, 30, 20)[0] == 0


def test_draw_defaults_and_errors(canvas, tmp_path):
    pygame.image.save(pygame.Surface((2, 2)), str(tmp_path / "s.png"))
    graphics.draw(graphics.new_sprite("s.png"))           # x e y valen 0 por defecto
    system = graphics.new_particle_system()
    with pytest.raises(TypeError, match="partículas"):
        graphics.draw(system, quad=graphics.new_quad(0, 0, 1, 1))
    with pytest.raises(TypeError, match="partículas"):
        graphics.draw("nave.png")


@pytest.mark.parametrize(
    ("settings", "error", "match"),
    [
        ({"life": 0}, ValueError, "life"),
        ({"speed": (5, 1)}, ValueError, "mínimo"),
        ({"speed": "rápido"}, TypeError, "speed"),
        ({"colors": []}, TypeError, "colors"),
        ({"colors": [(2, 0, 0)]}, ValueError, "de 0 a 1"),
        ({"size": 0}, ValueError, "size"),
        ({"gravity": "abajo"}, TypeError, "gravity"),
        ({"limit": 0}, ValueError, "limit"),
        ({"colors": [(1, "x", 0)]}, TypeError, "números"),
        ({"life": float("nan")}, ValueError, "finito"),
        ({"speed": (1, float("nan"))}, ValueError, "finito"),
        ({"direction": float("nan")}, ValueError, "finito"),
        ({"size": float("inf")}, ValueError, "finito"),
        ({"gravity": float("nan")}, ValueError, "finito"),
    ],
)
def test_bad_settings(settings, error, match):
    with pytest.raises(error, match=match):
        graphics.new_particle_system(**settings)


def test_bad_emit_and_update():
    system = graphics.new_particle_system()
    with pytest.raises(ValueError, match="count"):
        system.emit(-1, 0, 0)
    with pytest.raises(TypeError, match="count"):
        system.emit(1.5, 0, 0)
    with pytest.raises(TypeError, match="x debe ser un número"):
        system.emit(1, "a", 0)
    with pytest.raises(ValueError, match="y debe ser un número finito"):
        system.emit(1, 0, float("nan"))
    with pytest.raises(TypeError, match="dt"):
        system.update("x")
    with pytest.raises(ValueError, match="negativo"):
        system.update(-1)
    with pytest.raises(ValueError, match="finito"):
        system.update(float("nan"))
    assert system.count() == 0  # nada a medias


def test_many_particles_fit_in_a_frame(canvas):
    """Plan 0.3: muchas partículas a la vez no bajan de 60 FPS (16,7 ms)."""
    big = pygame.Surface((640, 480))
    graphics._open(big, canvas.get_size() and graphics._root)
    system = graphics.new_particle_system(
        colors=[(1, 0.6, 0.1), (1, 0.9, 0.3), (0.6, 0.6, 0.6)], speed=(20, 200), life=(0.5, 2.0), limit=2000
    )
    for _ in range(20):
        system.emit(100, random.uniform(0, 640), random.uniform(0, 480))
    begin = time.perf_counter()
    frames = 30
    for _ in range(frames):
        system.update(1 / 60)
        graphics.draw(system)
    per_frame = (time.perf_counter() - begin) / frames
    assert system.count() == 2000
    assert per_frame < 0.008, f"{per_frame * 1000:.2f} ms por fotograma con 2000 partículas"


def test_size_and_color_change_over_life(canvas):
    """Desde 0.15 (D-086): end_size y end_color."""
    system = graphics.new_particle_system(colors=[(1, 0, 0)], end_color=(0, 0, 1), speed=0,
                                          size=2, end_size=10, life=1.0)
    system.emit(1, 20, 20)
    graphics.draw(system)
    assert pixel(canvas, 20, 20)[0] > 200 and pixel(canvas, 23, 20) == (0, 0, 0)  # roja y pequeña
    graphics.clear()
    system.update(0.5)
    graphics.draw(system)
    red, _green, blue = pixel(canvas, 22, 20)                 # a media vida ya mide 6 (de 17 a 22)
    assert blue > 0 and red > 0
    graphics.clear()
    system.update(0.45)
    graphics.draw(system)
    red, _green, blue = pixel(canvas, 24, 20)                 # casi al final: grande y azul
    assert blue > red


def test_spin_turns_the_squares_and_no_spin_keeps_them_straight(canvas):
    straight = graphics.new_particle_system(speed=0, size=8, life=10)
    straight.emit(5, 20, 20)
    assert {p[9] for p in straight._particles} == {0.0}      # como antes de 0.15
    spinning = graphics.new_particle_system(colors=[(1, 1, 1)], speed=0, size=8, life=10, spin=90)
    spinning.emit(1, 40, 40)
    spinning._particles[0][9] = 0.0
    spinning.update(0.5)                                      # 45°: un rombo
    assert spinning._particles[0][9] == pytest.approx(45)
    graphics.draw(spinning)
    assert pixel(canvas, 40, 35) != (0, 0, 0)                # la punta de arriba
    assert pixel(canvas, 36, 36) == (0, 0, 0)                # la esquina del cuadrado derecho, vacía


def test_damping_slows_them_down():
    system = graphics.new_particle_system(speed=100, direction=0, life=10, damping=1)
    system.emit(1, 0, 0)
    for _ in range(60):
        system.update(1 / 60)
    assert 30 < math.hypot(*system._particles[0][2:4]) < 45  # ≈ 100·e⁻¹


def test_rate_emits_from_its_position_without_losing_fractions():
    system = graphics.new_particle_system(rate=30, speed=0, life=10)
    assert system.get_rate() == 30 and system.get_position() == (0, 0)
    system.set_position(5, 7)
    for _ in range(10):
        system.update(1 / 60)                                 # 10/60 s · 30 = 5
    assert system.count() == 5
    assert {tuple(p[:2]) for p in system._particles} == {(5.0, 7.0)}
    system.set_rate(0)
    system.update(1)
    assert system.count() == 5
    with pytest.raises(ValueError, match="rate"):
        system.set_rate(-1)
    with pytest.raises(ValueError, match="finito"):
        system.set_position(float("inf"), 0)


@pytest.mark.parametrize(
    ("settings", "error", "match"),
    [
        ({"end_size": 0}, ValueError, "end_size"),
        ({"end_color": (1, 2, 0)}, ValueError, "de 0 a 1"),
        ({"spin": "rápido"}, TypeError, "spin"),
        ({"damping": -1}, ValueError, "damping"),
        ({"rate": float("nan")}, ValueError, "finito"),
    ],
)
def test_bad_new_settings(settings, error, match):
    with pytest.raises(error, match=match):
        graphics.new_particle_system(**settings)
