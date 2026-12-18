# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Batalla de robots, el juego de ejemplo de lucha para dos (desde 0.9)."""

import pytest

import pypex as px
from games.robots import main as robots
from pypex import gamepad

from .conftest import key
from .test_gamepad_juegos import added, button

DT = 1 / 60


class Silent:
    def play(self):
        pass

    def set_pan(self, pan):
        pass


class NoSparks:
    def emit(self, *args):
        pass

    def update(self, dt):
        pass

    def draw(self):
        pass


@pytest.fixture(autouse=True)
def quiet(monkeypatch):
    """Sin sonido ni partículas, para las pruebas que no pasan por load()."""
    monkeypatch.setattr(robots, "sounds", {n: Silent() for n in ("jump", "punch", "smash", "ko", "win", "pickup", "laser", "boom", "zap", "whoosh")},
                        raising=False)
    monkeypatch.setattr(robots, "blows", {"punch": [Silent()], "smash": [Silent()]}, raising=False)
    monkeypatch.setattr(robots, "items_on", False)  # las pruebas de objetos los ponen ellas
    monkeypatch.setattr(robots, "difficulty", "Normal")
    monkeypatch.setattr(robots, "arena", "Desguace")
    monkeypatch.setattr(robots, "cutins_on", False)  # las pruebas de poderes no esperan la presentación
    monkeypatch.setattr(robots, "dust", NoSparks(), raising=False)
    monkeypatch.setattr(robots, "picks", [0, 1])  # Tuerca contra Voltio
    monkeypatch.setattr(robots, "ready", [False, False])
    monkeypatch.setattr(robots, "sparks", NoSparks(), raising=False)
    monkeypatch.setattr(robots, "metal", {1: NoSparks(), -1: NoSparks()}, raising=False)
    monkeypatch.setattr(robots, "glints", NoSparks(), raising=False)
    monkeypatch.setattr(robots, "axis", lambda number: 0)
    monkeypatch.setattr(robots, "holding_down", lambda number: False)


@pytest.fixture(autouse=True)
def two_players(monkeypatch):
    """Las pruebas de la pelea mueven a los dos robots a mano."""
    monkeypatch.setattr(robots, "players", 2)


def face_off(x=300, percent=0):
    """Los dos robots en el suelo, juntos, el naranja mirando al azul."""
    robots.new_game()
    orange, blue = robots.robots
    for robot, left in ((orange, x), (blue, x + 20)):
        robot.update(respawn=0.0, on_ground=True)
        robot["rect"].x, robot["rect"].y = left, robots.FLOOR.top - robot["rect"].height
    orange["facing"] = 1
    blue["percent"] = percent
    return orange, blue


def run(seconds):
    for _ in range(int(seconds / DT)):
        robots.update(DT)


def test_a_hit_adds_damage_and_knocks_back_more_with_more_percent():
    speeds = []
    for percent in (0, 100):
        orange, blue = face_off(percent=percent)
        robots.action(0, "strong")
        run(0.35)
        assert blue["percent"] == percent + robots.ATTACKS["strong"]["damage"]
        speeds.append(abs(blue["vx"]))
    assert speeds[1] > 2 * speeds[0] > 0


def test_a_light_hit_at_zero_does_not_knock_out_but_a_strong_one_at_200_does():
    orange, blue = face_off()
    robots.action(0, "light")
    run(3)
    assert blue["stocks"] == robots.STOCKS and blue["on_ground"]

    orange, blue = face_off(percent=200)
    robots.action(0, "strong")
    run(3)
    assert blue["stocks"] == robots.STOCKS - 1 and blue["percent"] == 0


def test_each_swing_hits_once_and_the_respawn_protects():
    orange, blue = face_off()
    robots.action(0, "light")
    run(0.3)
    assert blue["percent"] == robots.ATTACKS["light"]["damage"]

    orange, blue = face_off()
    blue["respawn"] = 1.0
    robots.action(0, "strong")
    run(0.4)
    assert blue["percent"] == 0


def test_a_fast_hit_interrupts_a_strong_one_being_charged():
    orange, blue = face_off()
    blue["facing"] = -1
    robots.action(0, "strong")
    robots.action(1, "light")
    run(0.4)
    assert orange["percent"] > 0 and blue["percent"] == 0


def test_down_drops_through_a_thin_ledge_but_not_the_floor(monkeypatch):
    robots.new_game()
    robot = robots.robots[0]
    ledge = robots.LEDGES[0]
    robot.update(respawn=0.0)
    robot["rect"].x, robot["rect"].y = ledge.x + 20, ledge.top - robot["rect"].height - 10
    run(0.3)
    assert robot["on_ground"] and robot["rect"].bottom == ledge.top
    monkeypatch.setattr(robots, "holding_down", lambda number: number == 0)
    run(0.5)
    assert robot["rect"].bottom == robots.FLOOR.top  # atravesó la fina; la principal es maciza


def test_double_jump_only_once_in_the_air():
    robots.new_game()
    robot = robots.robots[0]
    run(1.5)
    assert robot["on_ground"]
    robots.jump(robot)
    run(0.1)
    robots.jump(robot)
    assert robot["vy"] < 0 and robot["jumps"] == 0
    robot["vy"] = 100
    robots.jump(robot)
    assert robot["vy"] == 100


def test_last_robot_standing_wins():
    orange, blue = face_off()
    blue["stocks"] = 1
    blue["rect"].y = robots.HEIGHT + 300
    run(DT)
    assert robots.state == "over" and robots.winner == 0


def test_keyboard_starts_and_both_players_attack(frames):
    seen = {}

    def update(dt):
        robots.update(dt)
        if robots.state == "fight":
            seen.update({n: r["attack"]["kind"] for n, r in enumerate(robots.robots) if r["attack"]})

    robots.state = "title"
    # Portada → menú → «2 JUGADORES» → cada uno confirma su robot → pelea.
    frames([[], [key("return")], [key("down")], [key("space")], [key("g")], [key("k")], [],
            [key("g")], [key("l")], []], dt=DT)
    px.run(game={**vars(robots), "update": update})
    assert seen == {0: "light", 1: "strong"}


def test_gamepad_one_controls_the_orange_robot(frames, monkeypatch):
    monkeypatch.setattr(gamepad, "_open_device", lambda index: 100 + index)
    seen = []

    def update(dt):
        robots.update(dt)
        if robots.state == "fight":
            seen.append(robots.robots[0]["attack"] and robots.robots[0]["attack"]["kind"])

    robots.state = "title"
    frames([[added()], [button("START")], [button("A")], [button("A")], [], [button("B")], []], dt=DT)
    px.run(game={**vars(robots), "update": update})
    assert "strong" in seen


# --- La máquina --------------------------------------------------------------


def test_the_menu_chooses_one_or_two_players(frames):
    seen = []

    def update(dt):
        robots.update(dt)
        if robots.state == "fight":
            seen.append([r["cpu"] is not None for r in robots.robots])

    robots.go("title")
    frames([[], [key("return")], [key("down")], [key("up")], [key("return")], [key("return")], []], dt=DT)
    px.run(game={**vars(robots), "update": update})
    assert seen[-1] == [False, True]  # contra la máquina: el azul lo lleva ella


def test_menu_difficulty_controls_and_back():
    robots.go("menu")
    robots.difficulty = "Normal"
    for k in ("down", "down", "right"):
        robots.keypressed(k)
    assert robots.difficulty == "Difícil"
    robots.keypressed("left")
    robots.keypressed("left")
    assert robots.difficulty == "Fácil"
    robots.keypressed("down")
    robots.keypressed("right")
    assert robots.arena == "Azotea"
    robots.keypressed("left")
    robots.keypressed("down")
    robots.keypressed("right")
    assert robots.items_on
    robots.keypressed("down")
    robots.keypressed("down")
    robots.keypressed("right")
    assert robots.cutins_on is True  # el arreglo la quita; la flecha la vuelve a poner
    robots.keypressed("down")
    robots.keypressed("return")
    assert robots.state == "controls"
    robots.keypressed("escape")
    assert robots.state == "menu"
    robots.keypressed("escape")
    assert robots.state == "title"


def test_escape_pauses_the_fight_and_the_pause_menu_works():
    face_off()
    robots.keypressed("escape")
    assert robots.state == "pause"
    before = robots.robots[0]["rect"].y
    run(0.5)
    assert robots.robots[0]["rect"].y == before  # en pausa nada se mueve
    robots.keypressed("escape")
    assert robots.state == "fight"
    robots.keypressed("escape")
    for _ in range(3):
        robots.keypressed("down")
    robots.keypressed("return")
    assert robots.state == "menu"


def test_the_end_menu_offers_a_rematch():
    orange, blue = face_off()
    blue["stocks"] = 1
    blue["rect"].y = robots.HEIGHT + 300
    run(DT)
    assert robots.state == "over" and robots.MENUS["over"][robots.choice] == "REVANCHA"
    robots.keypressed("return")
    assert robots.state == "fight" and robots.robots[1]["stocks"] == robots.STOCKS


def test_the_machine_beats_a_player_who_does_not_move(monkeypatch):
    monkeypatch.setattr(robots, "players", 1)
    robots.random.seed(1)
    robots.new_game()
    run(60)
    assert robots.state == "over" and robots.winner == 1


def test_two_machines_only_lose_lives_to_hits(monkeypatch):
    """Ninguna se tira sola de la pantalla: cada vida perdida viene de un golpe."""
    monkeypatch.setattr(robots, "players", 0)
    robots.random.seed(2)
    robots.new_game()
    last_hit = {0: -9.0, 1: -9.0}
    elapsed = 0.0
    for _ in range(int(40 / DT)):
        for robot in robots.robots:
            if robot["hitstun"] > 0:
                last_hit[robot["number"]] = elapsed
        before = [robot["stocks"] for robot in robots.robots]
        robots.update(DT)
        elapsed += DT
        for robot in robots.robots:
            if robot["stocks"] < before[robot["number"]]:
                assert elapsed - last_hit[robot["number"]] < 3
        if robots.state != "fight":
            break
    assert sum(robots.STOCKS - robot["stocks"] for robot in robots.robots) > 0


# --- Objetos -----------------------------------------------------------------


def drop_item(kind, x, y=100):
    robots.items.append({"kind": kind, "rect": px.Rect(x, y, 14, 14), "vy": 0.0, "life": robots.ITEM_LIFE})


def test_items_fall_onto_a_platform_and_are_taken_by_walking_over_them():
    orange, blue = face_off()
    drop_item("sword", 140)  # sin plataformas finas encima: cae al suelo
    run(1)
    item = robots.items[0]
    assert item["rect"].bottom == robots.FLOOR.top
    orange["rect"].x = item["rect"].x
    run(DT * 2)
    assert robots.items == [] and orange["item"] == {"kind": "sword", "uses": robots.ITEMS["sword"]["uses"]}


def test_items_only_fall_with_the_option_on_and_vanish_if_nobody_takes_them(monkeypatch):
    face_off()
    run(20)
    assert robots.items == []
    monkeypatch.setattr(robots, "items_on", True)
    run(robots.ITEM_EVERY[1])
    assert robots.items
    monkeypatch.setattr(robots, "items_on", False)
    run(robots.ITEM_LIFE + 1)
    assert robots.items == []


def test_the_sword_reaches_further_and_hits_harder():
    orange, blue = face_off()
    blue["rect"].x = orange["rect"].right + 28  # fuera del alcance del brazo
    robots.action(0, "light")
    run(0.4)
    assert blue["percent"] == 0
    orange, blue = face_off()
    blue["rect"].x = orange["rect"].right + 28
    orange["item"] = {"kind": "sword", "uses": 2}
    robots.action(0, "light")
    run(0.4)
    assert blue["percent"] == robots.ATTACKS["light"]["damage"] + robots.ITEMS["sword"]["damage"]
    assert orange["item"]["uses"] == 1


def test_the_laser_hits_from_afar_and_runs_out():
    orange, blue = face_off()
    blue["rect"].x = orange["rect"].x + 200
    orange["item"] = {"kind": "laser", "uses": 1}
    robots.action(0, "light")
    assert orange["item"] is None  # era el último disparo
    run(0.6)
    assert blue["percent"] == robots.ITEMS["laser"]["damage"] and robots.shots == []


def test_a_bomb_explodes_on_contact_and_throws_everyone_nearby():
    orange, blue = face_off()
    blue["rect"].x = orange["rect"].x + 70
    orange["item"] = {"kind": "bomb", "uses": 1}
    robots.action(0, "light")
    assert orange["item"] is None and len(robots.bombs) == 1
    run(1)
    assert robots.bombs == [] and blue["percent"] == robots.ITEMS["bomb"]["damage"]


def test_losing_a_life_loses_the_item():
    orange, blue = face_off()
    blue["item"] = {"kind": "laser", "uses": 5}
    blue["rect"].y = robots.HEIGHT + 300
    run(DT)
    assert blue["item"] is None and blue["stocks"] == robots.STOCKS - 1


def test_the_machine_goes_for_an_item_and_uses_it(monkeypatch):
    monkeypatch.setattr(robots, "players", 1)
    robots.random.seed(4)
    robots.new_game()
    orange = robots.robots[0]
    orange["rect"].x = 140  # en el suelo, a la altura a la que dispara la máquina
    run(2)
    drop_item("laser", 480, y=robots.FLOOR.top - 40)
    machine = robots.robots[1]
    fired = False
    for _ in range(int(10 / DT)):
        robots.update(DT)
        item = machine["item"]
        fired = fired or (item is not None and item["uses"] < robots.ITEMS["laser"]["uses"])
    assert fired  # la cogió y disparó (de cerca, el rayo acierta en el mismo fotograma)


def test_the_stick_moves_through_the_menu_one_step_per_tilt(frames, monkeypatch):
    monkeypatch.setattr(gamepad, "_open_device", lambda index: 100 + index)
    from .test_gamepad_juegos import stick

    robots.go("menu")
    robots.difficulty = "Normal"
    down, center, right = stick("LEFTY", 32767), stick("LEFTY", 0), stick("LEFTX", 32767)
    frames([[added()], [down], [], [center], [down], [center], [right], [], [stick("LEFTX", 0)], []], dt=DT)
    px.run(game=vars(robots))
    assert robots.choice == 2 and robots.difficulty == "Difícil"  # dos bajadas y una a la derecha


# --- Titanes y poderes -------------------------------------------------------


def test_choosing_robots_and_the_machine_picks_another(monkeypatch):
    monkeypatch.setattr(robots, "players", 1)
    robots.to_select()
    robots.keypressed("d")
    robots.keypressed("d")
    robots.keypressed("return")
    assert robots.state == "fight"
    assert [r["kind"] for r in robots.robots][0] == 2  # Yunque
    assert robots.robots[1]["kind"] != 2


def test_heavier_robots_fly_less():
    distances = {}
    for kind in (2, 3):  # Yunque pesa 1,35; Hélice, 0,8
        robots.picks[1] = kind
        orange, blue = face_off(percent=60)
        robots.action(0, "strong")
        run(0.35)
        distances[kind] = abs(blue["vx"])
    assert distances[2] < distances[3]


def test_tuerca_dash_hits_from_afar_and_recharges():
    orange, blue = face_off()
    blue["rect"].x = orange["rect"].x + 120
    robots.action(0, "power")
    run(0.4)
    assert blue["percent"] == robots.POWERS["dash"]["damage"]
    assert orange["cool"] > 0
    robots.action(0, "power")
    assert orange["power"] is None  # recargando


def test_voltio_shock_throws_upwards():
    robots.picks[0] = 1
    orange, blue = face_off()
    robots.action(0, "power")
    run(0.2)
    assert blue["percent"] == robots.POWERS["shock"]["damage"] and blue["vy"] < 0


def test_yunque_pound_sends_a_wave_on_landing():
    robots.picks[0] = 2
    orange, blue = face_off()
    blue["rect"].x = orange["rect"].x + 50
    robots.action(0, "power")
    run(1)
    expected = round(robots.POWERS["pound"]["damage"] * robots.ROBOTS[2]["strength"])
    assert blue["percent"] == expected


def test_helice_rises_and_has_two_air_jumps():
    robots.picks[0] = 3
    orange, blue = face_off()
    assert orange["jumps"] == 2
    start = orange["rect"].y
    robots.action(0, "power")
    run(0.3)
    assert orange["rect"].y < start - 40


def test_a_fast_hit_stops_a_power_being_charged():
    robots.picks[0] = 1  # Voltio: la descarga tarda 0,12 s; el golpe rápido, 0,05 s
    orange, blue = face_off()
    blue["facing"] = -1
    robots.action(0, "power")
    robots.action(1, "light")
    run(0.3)
    assert orange["power"] is None and orange["percent"] > 0 and blue["percent"] == 0


def test_shake_fades_out_and_can_be_turned_off(monkeypatch):
    face_off()
    robots.add_trauma(0.5)
    run(0.03)
    robots.add_trauma(0.5)
    assert robots.trauma > 0.9
    run(1 / 1.6 + 0.1)
    assert robots.trauma == 0
    monkeypatch.setattr(robots, "shake_on", False)
    robots.add_trauma(1)
    assert robots.trauma == 0


def test_landing_squashes_and_the_shape_comes_back():
    orange, blue = face_off()
    orange["rect"].y -= 120
    run(0.6)
    run(0.5)
    assert orange["on_ground"] and abs(orange["squash"][0] - 1) < 0.01 and abs(orange["squash"][1] - 1) < 0.01


def test_the_dash_brakes_when_it_ends():
    orange, blue = face_off()
    blue["rect"].x = 470  # lejos: la embestida no le da
    orange["rect"].y -= 60  # en el aire, donde no frena el suelo
    orange["on_ground"] = False
    robots.action(0, "power")
    run(robots.POWERS["dash"]["time"] + 0.05)
    assert orange["power"] is None and abs(orange["vx"]) <= robots.ROBOTS[0]["run"]


# --- Arenas -------------------------------------------------------------------


def test_every_arena_sets_its_platforms_and_random_picks_one(monkeypatch):
    for name, data in robots.ARENAS.items():
        monkeypatch.setattr(robots, "arena", name)
        robots.new_game()
        assert robots.arena_now == name and robots.FLOOR.width == data["floor"][2]
        assert len(robots.LEDGES) == len(data["ledges"])
    monkeypatch.setattr(robots, "arena", "Al azar")
    robots.new_game()
    assert robots.arena_now in robots.ARENAS


def test_the_scaffold_moves_and_carries_who_stands_on_it(monkeypatch):
    monkeypatch.setattr(robots, "arena", "Azotea")
    orange, blue = face_off()
    scaffold = robots.LEDGES[-1]
    orange["rect"].x, orange["rect"].y = scaffold.x + 30, scaffold.top - orange["rect"].height
    orange["on_ground"] = True
    start = orange["rect"].x
    run(1)
    assert robots.standing_on(orange, scaffold)
    assert orange["rect"].x - start == scaffold.x - robots.ARENAS["Azotea"]["ledges"][-1][0] != 0


def test_a_steam_vent_warns_then_throws_up_once(monkeypatch):
    monkeypatch.setattr(robots, "arena", "Fundición")
    orange, blue = face_off(x=robots.ARENAS["Fundición"]["vents"][0])
    blue["rect"].x = 470
    run(robots.VENT["every"] - robots.VENT["blast"] - 0.3)
    assert robots.vent_state() == (0, "warn") and orange["percent"] == 0
    run(0.6)
    assert orange["percent"] == robots.VENT["damage"]  # un solo golpe aunque el chorro dure
    assert blue["percent"] == 0


def test_the_machine_steps_away_from_a_vent(monkeypatch):
    monkeypatch.setattr(robots, "arena", "Fundición")
    orange, blue = face_off()
    vent = robots.ARENAS["Fundición"]["vents"][0]
    blue["cpu"] = {"move": 0, "down": False, "wait": 5.0}
    blue["rect"].x, orange["rect"].x = vent + 3, 140
    run(robots.VENT["every"])
    assert blue["percent"] == 0


# --- Pantallas ----------------------------------------------------------------


def test_how_to_play_pages_turn_and_enter_reaches_the_menu():
    robots.go("controls")
    robots.keypressed("right")
    robots.keypressed("right")
    assert robots.page == 2
    robots.keypressed("left")
    assert robots.page == 1
    for _ in range(len(robots.PAGES)):
        robots.keypressed("right")
    assert robots.page == len(robots.PAGES) - 1  # no pasa de la última
    robots.keypressed("return")
    assert robots.state == "menu" and robots.page == 0


def test_every_screen_and_page_draws(frames, monkeypatch):
    """La portada, el menú, cada página, la elección, la pelea, la pausa y el final se dibujan."""
    monkeypatch.undo()  # con imágenes, sonidos y partículas de verdad

    def draw():
        for screen in ("title", "menu", "select", "fight", "pause", "over"):
            robots.state = screen
            robots.draw()
        robots.state = "controls"
        for page in range(len(robots.PAGES)):
            robots.page = page
            robots.draw()

    def load():
        robots.load()
        robots.new_game()
        robots.robots[0]["item"] = {"kind": "laser", "uses": 3}
        robots.picks[0] = 1
        robots.robots[0]["kind"] = 1  # Voltio: su descarga se dibuja aunque aún no haya avanzado
        robots.use_power(robots.robots[0])

    frames([[]] * 2, dt=DT)
    px.run(game={"load": load, "update": lambda dt: None, "draw": draw}, root="games/robots")


def test_using_a_power_shows_the_presentation_and_stops_the_game_a_moment(monkeypatch):
    monkeypatch.setattr(robots, "cutins_on", True)
    orange, blue = face_off()
    blue["rect"].x = orange["rect"].x + 120
    robots.action(0, "power")
    assert robots.cutin["robot"] is orange and robots.cutin["phrase"] in robots.PHRASES["tuerca"]
    start = orange["rect"].x
    run(robots.CUTIN_STOP - 0.05)
    assert orange["rect"].x == start  # quieto mientras sale el titán en grande
    run(robots.CUTIN)
    assert robots.cutin is None and blue["percent"] > 0  # y luego la embestida sigue


def test_hits_pop_a_comic_word_that_fades():
    orange, blue = face_off()
    robots.action(0, "light")
    run(0.15)
    assert [w["text"] for w in robots.popups] and robots.popups[0]["text"] in robots.WORDS["light"]
    run(1)
    assert robots.popups == []


def test_heavy_hits_and_lost_lives_shake_only_the_players_gamepad(monkeypatch):
    calls = []
    monkeypatch.setattr(px.gamepad, "vibrate", lambda strength, duration, gamepad=1: calls.append(gamepad))
    monkeypatch.setattr(robots, "players", 1)  # el azul lo maneja la máquina
    orange, blue = face_off()
    robots.hurt(blue, robots.ATTACKS["strong"], 1, heavy=True)
    robots.hurt(orange, robots.ATTACKS["light"], -1)
    assert calls == []  # el golpe fuerte fue a la máquina y el flojo no vibra
    robots.hurt(orange, robots.ATTACKS["strong"], -1, heavy=True)
    robots.lose_stock(orange)
    assert calls == [1, 1]


def test_the_camera_zooms_in_when_robots_are_close_and_not_without_shake(monkeypatch):
    orange, blue = face_off()
    robots.state = "fight"
    for _ in range(240):
        robots.follow(DT)
    assert robots.view["zoom"] == pytest.approx(robots.ZOOM_MAX, abs=0.01)
    blue["rect"].x = orange["rect"].x + 300  # lejos: se ve todo el escenario
    for _ in range(240):
        robots.follow(DT)
    assert robots.view["zoom"] == pytest.approx(1.0, abs=0.01)
    monkeypatch.setattr(robots, "shake_on", False)
    blue["rect"].x = orange["rect"].x + 20
    for _ in range(240):
        robots.follow(DT)
    assert robots.view["zoom"] == pytest.approx(1.0, abs=0.01)
