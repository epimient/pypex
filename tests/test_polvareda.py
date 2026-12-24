# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Polvareda, las carreras de motos con muelles y motores (D-075). Solo con ``[physics]``."""

import importlib.util
import math
import sys
from pathlib import Path

import pytest

pytest.importorskip("pymunk")

import pypex as px  # noqa: E402
from pypex import gamepad  # noqa: E402

from .conftest import key  # noqa: E402
from .test_f11_juegos import toggles  # noqa: E402
from .test_gamepad_juegos import added, button  # noqa: E402

GAME = Path(__file__).resolve().parents[1] / "games" / "motocross"
DT = 1 / 60


@pytest.fixture
def game(monkeypatch, tmp_path):
    """El módulo ``main`` del juego, recién cargado y guardando en una carpeta temporal."""
    monkeypatch.setenv("PYPEX_SAVE_DIR", str(tmp_path))
    monkeypatch.syspath_prepend(str(GAME))
    for name in ("moto", "circuitos"):
        monkeypatch.delitem(sys.modules, name, raising=False)
    spec = importlib.util.spec_from_file_location("polvareda_main", GAME / "main.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    yield module
    for name in ("moto", "circuitos"):
        sys.modules.pop(name, None)


def new_bike(game, track=0, skill=1.0):
    pieces = game.TRACKS[track]["pieces"]
    return game.moto.Bike(game.moto.build_track(pieces), "x", (1, 1, 1), skill, game.moto.find_logs(pieces))


def run(bike, seconds, dt=DT):
    for _ in range(round(seconds / dt)):
        bike.update(dt)


def test_tracks_are_continuous_and_never_too_steep(game):
    for track in game.TRACKS:
        ground = game.moto.build_track(track["pieces"])
        steps = [b - a for a, b in zip(ground, ground[1:])]
        assert max(abs(step) for step in steps) <= 40, track["name"]  # nunca un muro
        climb = max(-sum(steps[i:i + 8]) for i in range(len(steps) - 8)) / (8 * game.moto.GAP)
        # La moto debe poder subir desde parada: gravedad 900 × seno de la cuesta.
        assert 900 * math.sin(math.atan(climb)) < game.moto.POWER, track["name"]
        assert game.moto.finish_x(ground) > 10000


def test_the_bike_rests_on_its_springs(game):
    bike = new_bike(game)
    run(bike, 2)
    assert bike.on_ground() == 2 and bike.falls == 0
    assert abs(bike.frame.get_angle()) < 0.05 and abs(bike.frame.get_velocity()[0]) < 5


def test_throttle_moves_it_forward_and_the_brake_stops_it(game):
    bike = new_bike(game)
    bike.throttle = 1.0
    run(bike, 0.7)
    fast = bike.frame.get_velocity()[0]
    assert fast > 200
    bike.throttle = -1.0
    run(bike, 0.5)
    assert bike.frame.get_velocity()[0] < fast / 3


def test_the_turbo_is_faster_and_runs_out(game):
    distances = []
    for turbo in (False, True):
        bike = new_bike(game)
        bike.throttle, bike.turbo_on, bike.turbo = 1.0, turbo, 0.2
        run(bike, 1)
        distances.append(bike.frame.get_position()[0])
    assert distances[1] > distances[0] + 10 and bike.turbo == 0


def test_a_charged_jump_goes_higher_and_pushes_forward(game):
    tops, pushes = [], []
    for hold in (0.05, game.moto.CHARGE_TIME):
        bike = new_bike(game)
        run(bike, 0.5)
        start = bike.frame.get_position()[1]
        bike.jumping = True
        run(bike, hold)
        assert bike.jumps == 0 and bike.on_ground()  # salta al soltar
        bike.jumping = False
        bike.update(DT)
        pushes.append(bike.frame.get_velocity()[0])
        heights = []
        for _ in range(60):
            bike.update(DT)
            heights.append(start - bike.frame.get_position()[1])
        tops.append(max(heights))
    assert tops[1] > 55 and tops[1] > tops[0] * 2
    assert pushes[1] > pushes[0] + 50


def test_it_cannot_jump_again_in_the_air(game):
    bike = new_bike(game)
    for _ in range(2):
        bike.jumping = True
        run(bike, 0.1)
        bike.jumping = False
        run(bike, 0.2)
    assert bike.jumps == 1


def cross_a_log(game, jump):
    """Segundos en cruzar el primer tronco de Dunas, saliendo 250 píxeles antes."""
    bike = new_bike(game)
    log, elapsed = bike.logs[0], 0.0
    bike.place(log - 250)
    bike.push(450, 0)
    while bike.frame.get_position()[0] < log + 250 and elapsed < 10:
        game.moto.steer_rival(bike)
        bike.turbo_on = False
        bike.jumping = bike.jumping and jump
        bike.update(DT)
        elapsed += DT
    return elapsed, bike


def test_logs_are_on_the_track_and_jumping_them_pays(game):
    for track in game.TRACKS:
        ground, found = game.moto.build_track(track["pieces"]), game.moto.find_logs(track["pieces"])
        assert len(found) == sum(kind == "log" for kind, _, _ in track["pieces"]) >= 4
        for x in found:
            assert game.moto.height_at(ground, x - 40) - game.moto.height_at(ground, x) == pytest.approx(24, abs=1)
    with_jump, bike = cross_a_log(game, True)
    without, _ = cross_a_log(game, False)
    assert bike.jumps == 1 and bike.falls == 0 and with_jump < without - 0.15


def test_a_clean_landing_fills_the_turbo_and_a_crooked_one_does_not(game):
    for tilt, cleans in ((0.0, 1), (0.8, 0)):
        bike = new_bike(game)
        run(bike, 0.5)
        bike.turbo, bike.air = 0.0, 1.0
        bike.frame.set_angle(tilt)
        bike.land()
        assert bike.cleans == cleans and (bike.turbo > 0.1) == bool(cleans)


def test_touching_the_ground_with_the_head_is_a_fall_and_it_gets_back_up(game):
    bike = new_bike(game)
    center_x, center_y = bike.frame.get_position()
    for body in bike.parts:  # la moto entera, arriba y boca abajo
        x, y = body.get_position()
        body.set_position(2 * center_x - x, 2 * center_y - y - 100)
        body.set_angle(body.get_angle() + math.pi)
    run(bike, 1)
    assert bike.falls == 1 and bike.fallen > 0
    run(bike, game.moto.FALL_TIME + 1)
    assert bike.fallen == 0 and bike.on_ground() and abs(bike.frame.get_angle()) < 0.3


@pytest.mark.parametrize("lean", [-1, 1])
def test_leaning_in_the_air_flips_the_whole_bike_in_under_a_second(game, lean):
    bike = new_bike(game)
    for body in bike.parts:
        body.set_position(body.get_position()[0], body.get_position()[1] - 900)
    bike.lean = lean
    run(bike, 0.85)
    assert abs(bike.spin) > math.tau and bike.spin * lean > 0
    wheels = [math.dist(wheel.get_position(), bike.frame.get_position()) for wheel in bike.wheels]
    assert max(wheels) < 60  # sigue entera


def high_up(game):
    bike = new_bike(game)
    for body in bike.parts:
        body.set_position(body.get_position()[0], body.get_position()[1] - 900)
    bike.update(DT)
    return bike


def press(bike, direction, seconds):
    for _ in range(round(seconds / DT)):
        bike.lean_keys(direction, DT)
        bike.update(DT)


@pytest.mark.parametrize("way", [-1, 1])
def test_a_tap_places_the_bike_and_it_stays_there(game, way):
    bike = high_up(game)
    press(bike, way, 0.1)
    press(bike, 0, 0.25)
    placed = bike.frame.get_angle() * way
    assert math.radians(5) < placed < math.radians(30)  # una corrección, no un vuelco
    press(bike, 0, 0.3)
    assert bike.frame.get_angle() * way == pytest.approx(placed, abs=math.radians(4))


def test_holding_the_key_still_flips_the_bike(game):
    bike = high_up(game)
    press(bike, -1, 1.0)
    assert bike.spin < -math.tau


def test_without_touching_it_the_bike_keeps_its_own_turn(game):
    bike = high_up(game)
    bike.turn(2.0)
    run(bike, 0.3)
    assert bike.frame.get_angular_velocity() > 1


def test_the_landing_guide_is_where_it_really_lands(game):
    bike = new_bike(game)
    for body in bike.parts:
        body.set_position(body.get_position()[0], body.get_position()[1] - 150)
    bike.push(300, -200)
    bike.update(DT)
    x, seconds = bike.landing()
    elapsed = 0.0
    while not bike.on_ground() and elapsed < 3:
        bike.update(DT)
        elapsed += DT
    assert bike.frame.get_position()[0] == pytest.approx(x, abs=40)
    assert elapsed == pytest.approx(seconds, abs=0.12)


def test_a_wedged_bike_is_put_back_a_little_further(game):
    bike = new_bike(game)
    x = bike.frame.get_position()[0]
    wall = game.px.physics.new_body(bike.world, x + 70, game.moto.height_at(bike.ground, x) - 150, "static")
    game.px.physics.new_rectangle(wall, 20, 400)
    bike.throttle = 1.0
    run(bike, game.moto.STUCK_TIME + 2)
    assert bike.frame.get_position()[0] > x + 90


def test_bikes_share_the_track_and_ride_through_each_other(game):
    ground = game.moto.build_track(game.TRACKS[0]["pieces"])
    world = game.moto.new_track(ground)
    front, back = (game.moto.Bike(ground, name, (1, 1, 1), world=world) for name in ("a", "b"))
    back.place(game.moto.START_X - 60)  # la de atrás, encima de la otra
    back.throttle = 1.0
    for _ in range(120):
        for bike in (front, back):
            bike.update(DT)
        world.update(DT)
    assert back.frame.get_position()[0] > front.frame.get_position()[0] + 100
    assert front.falls == back.falls == 0 and front.on_ground() == 2  # a la de delante ni la rozó
    center_x, center_y = back.frame.get_position()
    for body in back.parts:  # la de atrás, entera y boca abajo: solo se cae ella
        x, y = body.get_position()
        body.set_position(2 * center_x - x, 2 * center_y - y - 100)
        body.set_angle(body.get_angle() + math.pi)
    for _ in range(120):
        world.update(DT)
    assert (front.falls, back.falls) == (0, 1)


def test_a_flip_in_the_air_fills_the_turbo(game):
    bike = new_bike(game)
    bike.turbo = 0.0
    bike.spin, bike.air = -math.tau * 0.9, 0.3
    bike.update(DT)  # está en el suelo: cuenta la voltereta
    assert bike.flips == 1 and bike.turbo == pytest.approx(game.moto.FLIP_PRIZE)
    run(bike, 0.2)
    assert bike.flips == 1


@pytest.mark.parametrize("track", range(3))
@pytest.mark.parametrize("dt", [1 / 30, 1 / 60, 1 / 144])
def test_rivals_finish_every_track(game, track, dt):
    bike = new_bike(game, track, 0.95)
    goal, elapsed = game.moto.finish_x(bike.ground), 0.0
    while bike.frame.get_position()[0] < goal and elapsed < 80:
        game.moto.steer_rival(bike)
        bike.update(dt)
        elapsed += dt
    assert elapsed < 80 and bike.falls <= 5


def test_a_race_from_the_title_to_the_record(game, frames, tmp_path):
    """Portada, cuenta atrás, carrera y meta, con los recursos de verdad."""
    seen = []

    def update(dt):
        if game.state == "race" and len(seen) == 0:
            seen.append("race")
            for body in game.bikes[0].parts:  # casi en la meta
                body.set_position(game.moto.finish_x(game.ground) - 60 + body.get_position()[0] - 300,
                                  body.get_position()[1] - 40)
        game.update(dt)

    start = [[key("return")], [key("return", down=False)]]
    frames([*start, *[[]] * 200, [key("up")], *[[]] * 200], dt=DT)
    px.run(game={**vars(game), "update": update}, root=GAME)
    assert seen == ["race"] and game.state == "over"
    assert game.ranking()[0] is game.bikes[0] and game.new_record
    assert "Dunas" in game.records
    assert "Dunas" in next(tmp_path.rglob("records*")).read_text(encoding="utf-8")


def test_the_jump_key_does_not_skip_the_results(game, frames):
    def load():
        game.load()
        game.start_race()
        game.clock = game.bikes[0].time = 30.0
        game.state = "over"
        game.accept()
        assert game.state == "over"
        game.clock += game.RESULTS_WAIT + 0.1
        game.accept()
        assert game.state == "title"
        px.quit()

    frames([[]])
    px.run(game={"load": load}, root=GAME)


def test_the_gamepad_chooses_a_track_and_starts(game, frames, monkeypatch):
    monkeypatch.setattr(gamepad, "_open_device", lambda index: 100 + index)
    frames([[added()], [button("DPAD_RIGHT")], [button("DPAD_RIGHT", down=False)], [button("A")], [], []], dt=DT)
    px.run(game=vars(game), root=GAME)
    assert game.state == "countdown" and game.track == 1 and len(game.bikes) == 4


def test_damaged_records_are_ignored(game, monkeypatch):
    for saved, expected in ((["x"], {}), ({"Dunas": "a", "Volcán": 30.5}, {"Volcán": 30.5})):
        monkeypatch.setattr(px.save, "read", lambda name, default, saved=saved: saved)
        assert game.load_records() == expected


def test_f11(game, frames):
    assert toggles(frames, vars(game), root=GAME)[:4] == [False, True, True, False]


def test_the_turbo_leaves_smoke_only_while_it_pushes(game, frames):
    """Desde 0.15: el humo sale solo (rate) desde la llama del turbo y se corta con él."""
    seen = []

    def update(dt):
        if game.state == "race":
            game.bikes[0].turbo = 1.0  # depósito lleno
        game.update(dt)
        if game.state == "race":
            seen.append(game.smoke.get_rate())

    # Enter: carrera. Arriba (gas) todo el rato; Mayús (turbo) un rato y se suelta.
    start = [[key("return")], [key("return", down=False), key("up")]]
    frames([*start, *[[]] * 200, [key("lshift")], *[[]] * 20, [key("lshift", down=False)], *[[]] * 60], dt=DT)
    px.run(game={**vars(game), "update": update}, root=GAME)
    assert seen[0] == 0 and 140 in seen and seen[-1] == 0
    assert game.smoke.count() == 0  # al apagarse el turbo, el humo se deshace
