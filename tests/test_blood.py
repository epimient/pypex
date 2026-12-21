# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""The Blood Hunt: los criterios de aceptación del documento maestro (§22).

Sus módulos (``datos``, ``estado``, ``titulo``…) se llaman como algunos de
Fortín: el arreglo ``blood`` los aparta mientras corren estas pruebas y los
devuelve al terminar.
"""

import importlib
import math
import random
import sys
from pathlib import Path

import pygame
import pytest

import pypex as px

GAME = Path(__file__).resolve().parents[1] / "games" / "blood"
MODULES = ["datos", "reglas", "registro", "estado", "recursos", "animacion", "interfaz", "mundo", "caceria", "mejora",
           "pausa", "resultado", "titulo", "salon", "archivo", "opciones"]


@pytest.fixture(scope="module")
def blood():
    """Los módulos del juego, importados desde su carpeta."""
    names = MODULES + ["blood_main", "make_animations", "make_sprites"]
    saved = {name: sys.modules.pop(name) for name in names if name in sys.modules}
    sys.path.insert(0, str(GAME))
    modules = {name: importlib.import_module(name) for name in MODULES}
    spec = importlib.util.spec_from_file_location("blood_main", GAME / "main.py")
    modules["main"] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modules["main"])
    yield modules
    for name in names:
        sys.modules.pop(name, None)
    sys.modules.update(saved)
    sys.path.remove(str(GAME))


def in_hunt(frames, blood, scenario, seed=1):
    """Ejecuta ``scenario(caceria)`` con el juego cargado y una cacería empezada."""
    caceria = blood["caceria"]
    frames([])

    def load():
        blood["main"].load()
        px.scene.switch(caceria, "black_hollow", "Prueba", seed=seed)
        scenario(caceria)
        px.quit()

    px.run(game={"load": load}, root=GAME)


# --- Puntuación y rachas (§22.2) ----------------------------------------------------------


def test_points_match_the_examples_of_the_document(blood):
    reglas = blood["reglas"]
    assert reglas.kill_points(10, 1.0) == 10
    combo = reglas.new_combo()
    for _ in range(50):
        reglas.combo_kill(combo)
    assert reglas.multiplier(combo) == 3.0
    assert reglas.kill_points(10, reglas.multiplier(combo)) == 30          # racha de 50: ×3
    assert reglas.kill_points(10, reglas.multiplier(combo), 2.0) == 60     # y con Luna de Sangre
    assert reglas.kill_points(150, 3.0) == 450                             # un desollado
    assert reglas.kill_points(10, 1.2) == 12 and reglas.kill_points(25, 1.2) == 30  # hacia abajo, sin error de coma


def test_each_rank_is_announced_once_and_the_combo_breaks_without_losing_points(blood):
    reglas = blood["reglas"]
    combo = reglas.new_combo()
    announced = [reglas.combo_kill(combo) for _ in range(30)]
    assert [a for a in announced if a] == ["LA CACERÍA HA COMENZADO", "SED DE JUSTICIA", "VERDUGO DE LA NOCHE"]
    assert announced[4] == "LA CACERÍA HA COMENZADO"  # la quinta eliminación ya usa ×1,2
    assert reglas.combo_tick(combo, 3.9) == 0
    reglas.combo_kill(combo)  # cada eliminación renueva la ventana de 4 s
    assert reglas.combo_tick(combo, 3.9) == 0
    assert reglas.combo_tick(combo, 0.2) == 31
    assert combo["count"] == 0 and reglas.multiplier(combo) == 1.0 and combo["best"] == 31
    jump = reglas.new_combo()
    jump["count"] = 99  # si se cruzan varios umbrales a la vez, se anuncia el más alto
    assert reglas.combo_kill(jump) == "MASACRE SAGRADA"
    long = reglas.new_combo()
    long["count"], long["rank"] = 5000, 8
    reglas.combo_kill(long)
    assert reglas.multiplier(long) == 15.0  # el multiplicador se detiene en ×15


def test_titles_follow_the_final_score(blood):
    title = blood["reglas"].title_for
    assert title(0) == "Alma perdida"
    assert title(999) == "Alma perdida" and title(1000) == "Iniciado de la Orden"
    assert title(37850) == "Verdugo carmesí"
    assert title(5_000_000) == "Leyenda del Último Sol"


# --- Horda, mejoras y narrador ------------------------------------------------------------


def test_the_horde_never_stops_and_changes_over_time(blood):
    reglas = blood["reglas"]
    assert set(reglas.horde_weights(0)) == {"villager", "villager_woman"}
    assert "stalker" in reglas.horde_weights(2.5) and "flayed" in reglas.horde_weights(6)
    assert reglas.spawn_rate(0) > 0 and reglas.spawn_rate(600) == blood["datos"].SPAWN["rate_max"]
    assert reglas.max_alive(0) < reglas.max_alive(5) <= reglas.max_alive(600) == 150
    rng = random.Random(3)
    picks = {reglas.pick_weighted({"a": 1, "b": 3}, rng) for _ in range(200)}
    assert picks == {"a", "b"}


def test_upgrades_skip_the_ones_at_their_maximum(blood):
    reglas, datos = blood["reglas"], blood["datos"]
    rng = random.Random(1)
    assert len(set(reglas.upgrade_choices({}, rng))) == 3
    almost = {key: upgrade["max"] for key, upgrade in datos.UPGRADES.items()}
    almost["feet"] = 0
    assert reglas.upgrade_choices(almost, rng) == ["feet"]
    almost["feet"] = 3
    assert reglas.upgrade_choices(almost, rng) == ["fallback"]
    assert reglas.upgrade_info("fallback")["name"] == "Agua de la Orden"


def test_the_announcer_keeps_two_bands_and_rests_between_minor_phrases(blood):
    reglas = blood["reglas"]
    announcer = reglas.new_announcer()
    assert reglas.announce(announcer, 0.0, "MENOR", 0)
    assert not reglas.announce(announcer, 2.0, "OTRA MENOR", 0)  # 6 s mínimos entre frases menores
    reglas.announce(announcer, 2.0, "RACHA", 2)
    assert announcer["main"]["title"] == "RACHA"
    reglas.announcer_tick(announcer, 1.0)
    reglas.announce(announcer, 3.0, "HITO", 1)
    assert announcer["second"]["title"] == "HITO"  # la de menos prioridad va debajo
    reglas.announcer_tick(announcer, 1.0)  # la de arriba se acaba: la de abajo sube
    assert announcer["main"]["title"] == "HITO" and announcer["second"] is None
    rng = random.Random(2)
    said = [reglas.phrase(announcer, "start", rng) for _ in range(30)]
    assert all(a != b for a, b in zip(said, said[1:]))  # nunca la misma frase dos veces seguidas


# --- Salón de los Cazadores (§22.3) ---------------------------------------------------------


def make_run(registro, run_id, score, **extra):
    run = {"run_id": run_id, "player_name": "Ana", "scenario_id": "black_hollow", "score": score,
           "survival_ms": 60000, "kills": 10, "bosses_defeated": 0, "level_reached": 2, "max_combo": 5,
           "title_id": "Alma perdida", "finished_at": "2026-12-17T10:00:00+00:00",
           "rules_version": registro.RULES_VERSION, "status": "completed", "seed": None}
    run.update(extra)
    return run


def test_ranking_order_ties_and_abandoned_hunts(blood):
    registro = blood["registro"]
    runs = [
        make_run(registro, "a", 500),
        make_run(registro, "b", 900),
        make_run(registro, "c", 500, survival_ms=90000),               # empata: gana más tiempo vivo
        make_run(registro, "d", 500, kills=20),                        # luego más bajas
        make_run(registro, "e", 500, finished_at="2026-12-16T10:00:00+00:00"),  # luego la más antigua
        make_run(registro, "f", 5000, status="abandoned"),             # no entra en la clasificación
        make_run(registro, "g", 7000, rules_version="0"),              # otro balance tampoco
        make_run(registro, "h", 800, scenario_id="castle"),
    ]
    assert [r["run_id"] for r in registro.ranking(runs)] == ["b", "h", "c", "d", "e", "a"]
    assert [r["run_id"] for r in registro.ranking(runs, "castle")] == ["h"]
    assert len(registro.history(runs)) == 8  # el historial lo guarda todo
    rows, number, pages = registro.page(list(range(20)), 5, size=8)
    assert (rows, number, pages) == ([16, 17, 18, 19], 2, 3)
    assert registro.position(registro.ranking(runs), "d") == 4


def test_records_name_the_highest_one_beaten(blood):
    registro = blood["registro"]
    before = [make_run(registro, "a", 900), make_run(registro, "b", 400, scenario_id="castle", player_name="Bea")]
    assert registro.records_beaten(before, make_run(registro, "n", 1000)) == "general"
    assert registro.records_beaten(before, make_run(registro, "n", 500, scenario_id="castle")) == "scenario"
    assert registro.records_beaten(before, make_run(registro, "n", 300, scenario_id="castle", player_name="Cris")) == "personal"
    assert registro.records_beaten(before, make_run(registro, "n", 100, player_name="Ana")) is None


def test_hunts_are_saved_once_and_survive_closing_the_game(frames, blood, save_folder):
    registro = blood["registro"]
    run = make_run(registro, "x1", 123)

    def load():
        assert registro.save_run(run) and registro.save_run(run)  # reintentar no la duplica
        registro.save_run(make_run(registro, "x2", 123))          # mismo nombre, otra partida: se guardan las dos
        px.quit()

    frames([])
    px.run(game={"load": load}, root=GAME)
    seen = []
    frames([])
    px.run(game={"load": lambda: (seen.extend(registro.load_runs()), px.quit())}, root=GAME)
    assert [r["run_id"] for r in seen] == ["x1", "x2"]


# --- La cacería (§22.1) ---------------------------------------------------------------------


def test_a_creature_killed_twice_in_one_frame_scores_once(frames, blood):
    def scenario(caceria):
        caceria.spawn("villager", 900, 505)
        enemy = caceria.enemies[-1]
        caceria.damage(enemy, 999, 800, 505, 0)
        caceria.damage(enemy, 999, 800, 505, 0)
        caceria.kill(enemy)
        assert caceria.run["kills"] == 1 and caceria.run["score"] == 10 and caceria.combo["count"] == 1
        caceria.run["moon"] = 30  # con Luna de Sangre, el doble
        caceria.spawn("villager", 900, 505)
        caceria.kill(caceria.enemies[-1])
        assert caceria.run["score"] == 30

    in_hunt(frames, blood, scenario)


def test_creatures_appear_off_screen_and_keep_coming(frames, blood):
    def scenario(caceria):
        mundo = blood["mundo"]
        seen = set()
        for _ in range(60 * 30):  # medio minuto
            caceria.run["time"] += 1 / 60
            caceria.spawn_horde(1 / 60)
            for enemy in caceria.enemies:
                if enemy.get("checked"):
                    continue
                enemy["checked"] = True
                assert abs(enemy["x"] - caceria.hunter["x"]) > 300 or abs(enemy["y"] - caceria.hunter["y"]) > 170
                assert not mundo.blocked(enemy["x"], enemy["y"])
            if caceria.run["time"] % 1 < 1 / 60:
                caceria.enemies[:] = caceria.enemies[: len(caceria.enemies) // 2]  # el cazador mata la mitad
            if caceria.run["time"] > 25:
                seen.add(caceria.run["next_id"])
        assert caceria.run["next_id"] > 50 and len(seen) > 1  # siguen llegando al final

    in_hunt(frames, blood, scenario)


def test_moving_diagonally_is_not_faster(frames, blood, monkeypatch):
    held = set()
    monkeypatch.setattr(px.keyboard, "is_down", lambda *keys: any(k in held for k in keys))

    def scenario(caceria):
        speeds = []
        for keys in ({"d"}, {"d", "s"}):
            held.clear()
            held.update(keys)
            caceria.hunter.update(x=800.0, y=505.0)
            caceria.update_hunter(0.1)
            speeds.append(math.hypot(caceria.hunter["x"] - 800, caceria.hunter["y"] - 505))
        assert speeds[0] == pytest.approx(speeds[1])

    in_hunt(frames, blood, scenario)


def test_pause_freezes_the_clock_and_the_combo(frames, blood):
    caceria, pausa = blood["caceria"], blood["pausa"]
    escape = [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)]
    seen = {}
    frames([[], [], escape, [], [], [], []])

    def load():
        blood["main"].load()
        px.scene.switch(caceria, "black_hollow", "Prueba", seed=1)
        caceria.combo["count"], caceria.combo["timer"] = 7, 2.0
        px.scene.push(pausa)

    px.run(game={"load": load, "update": lambda dt: seen.setdefault("frames", []).append(
        (px.scene.current().__name__, round(caceria.run["time"], 3), round(caceria.combo["timer"], 3)))},
        root=GAME)
    frames_seen = seen["frames"]
    paused = [f for f in frames_seen if f[0] == "pausa"]
    assert paused and all(f[1] == 0 and f[2] == 2.0 for f in paused)  # en pausa no corre nada
    assert any(f[0] == "caceria" for f in frames_seen)                  # Esc vuelve a la cacería


def test_pause_asks_before_losing_the_hunt_and_opens_the_options(frames, blood):
    pausa, opciones, registro = blood["pausa"], blood["opciones"], blood["registro"]

    def scenario(caceria):
        px.scene.push(pausa)
        pausa.pick(1)  # Opciones: al volver, la misma pausa y la misma cacería
        assert px.scene.current() is opciones
        opciones.keypressed("escape")
        assert px.scene.current() is pausa and not caceria.run["finished"]
        pausa.pick(3)  # Abandonar pregunta, con el «No» marcado
        assert pausa.confirm == 3 and pausa.menu["selected"] == 0
        pausa.draw()
        pausa.keypressed("return")
        assert pausa.confirm is None and px.scene.current() is pausa
        pausa.pick(3)
        pausa.keypressed("escape")  # Escape también es «No»
        assert pausa.confirm is None and registro.load_runs() == []
        pausa.pick(3)
        pausa.pick(1)
        assert px.scene.current() is blood["titulo"]
        assert [run["status"] for run in registro.load_runs()] == ["abandoned"]

    in_hunt(frames, blood, scenario)


def test_dying_ends_the_hunt_saves_it_and_shows_the_result(frames, blood):
    def scenario(caceria):
        caceria.run["score"] = 1200
        caceria.hurt_hunter(1000, 800)
        for _ in range(200):
            if px.scene.current() is caceria:
                caceria.update(1 / 60)
        assert px.scene.current() is blood["resultado"]
        saved = blood["registro"].load_runs()
        assert len(saved) == 1 and saved[0]["status"] == "completed"
        assert saved[0]["title_id"] == "Iniciado de la Orden" and saved[0]["score"] == 1200
        assert caceria.finish("completed")["run_id"] == saved[0]["run_id"]  # cerrar dos veces no duplica
        assert len(blood["registro"].load_runs()) == 1

    in_hunt(frames, blood, scenario)


def test_leveling_up_pauses_for_an_upgrade(frames, blood):
    def scenario(caceria):
        caceria.gain_xp(blood["datos"].xp_for_level(1))
        caceria.update(1 / 60)
        assert px.scene.current() is blood["mejora"]
        mejora = blood["mejora"]
        before = caceria.hunter["max_health"]
        mejora.choices[:] = ["vigor"]
        mejora.choose(0)
        assert px.scene.current() is caceria and caceria.hunter["max_health"] == before + 20
        assert caceria.hunter["level"] == 2 and caceria.hunter["pending"] == 0

    in_hunt(frames, blood, scenario)


def test_the_whole_game_runs_menus_and_a_hunt_without_a_screen(frames, blood):
    """Del menú a la cacería con el teclado: Enter, nombre, Enter, Enter; y dos segundos de juego."""
    def key(name):
        return [pygame.event.Event(pygame.KEYDOWN, key=getattr(pygame, f"K_{name}"))]

    text = [pygame.event.Event(pygame.TEXTINPUT, text="Ana")]
    frames([[], key("RETURN"), text, key("RETURN"), key("RETURN")] + [[]] * 120)
    seen = []
    px.run(game={"load": blood["main"].load, "update": lambda dt: seen.append(px.scene.current())}, root=GAME)
    caceria = blood["caceria"]
    assert seen[-1] is caceria and caceria.run["name"] == "Ana" and caceria.run["time"] > 1.5
    assert blood["estado"].settings["name"] == "Ana"


# --- Animación ------------------------------------------------------------------------------


def test_the_hunter_shows_what_he_is_doing(frames, blood):
    animacion = blood["animacion"]

    def scenario(caceria):
        h = caceria.hunter
        assert caceria.hunter_action(h)[0] == "idle"
        h["moving"] = True
        assert caceria.hunter_action(h)[0] == "walk"
        caceria.shoot()
        assert caceria.hunter_action(h)[0] == "shoot"
        caceria.swing()
        assert caceria.hunter_action(h)[0] == "attack"
        caceria.hurt_hunter(5, h["x"] + 50)
        assert caceria.hunter_action(h) == ("hurt", 0.0) and h["hurt_side"] == 1
        caceria.spawn("villager", 900, 505)
        caceria.kill(caceria.enemies[-1])
        assert len(caceria.corpses) == 1  # cae y se hunde antes de desaparecer
        for _ in range(80):
            caceria.update(1 / 60)
        assert caceria.corpses == []
        caceria.spawn("flayed", 830, 505)
        caceria.spawn("baron", 760, 505)
        caceria.update_enemy(caceria.enemies[-2], 1 / 60)
        assert caceria.enemies[-2]["state"] == "windup" and caceria.enemies[-2]["windup"] == 0.75
        caceria.enemies[-1]["timer"] = 0
        caceria.update_enemy(caceria.enemies[-1], 1 / 60)
        assert caceria.enemies[-1]["state"] == "windup" and caceria.enemies[-1]["windup"] == 0.6
        caceria.enemies[-2]["timer"] = 0.3  # se prepara para golpear
        caceria.enemies[-1].update(state="dash", timer=0.2)
        px.graphics.clear()
        caceria.draw()

    in_hunt(frames, blood, scenario)
    assert animacion.direction_of(-math.pi / 2) == "up" and animacion.direction_of(math.pi / 2) == "down"
    assert animacion.direction_of(0) == "right" and animacion.direction_of(math.pi) == "right"  # volteada
    assert animacion.direction_of(math.pi / 4) == "downright" and animacion.direction_of(-3 * math.pi / 4) == "upright"
    for action in ("attack", "shoot", "hurt"):  # al acabar, cada golpe vuelve a su sitio
        assert animacion.pose(action, animacion.LENGTH[action], 1)[:5] == pytest.approx((0, 0, 0, 1, 1))
    assert animacion.pose("dodge", animacion.LENGTH["dodge"], 1)[2] == pytest.approx(math.tau)  # una vuelta entera


def test_animation_strips_are_cleaned_aligned_and_used(frames, blood, tmp_path, monkeypatch):
    recursos, animacion = blood["recursos"], blood["animacion"]
    sys.path.insert(0, str(GAME / "assets"))
    try:
        make = importlib.import_module("make_animations")
    finally:
        sys.path.remove(str(GAME / "assets"))
    monkeypatch.setattr(make, "OUT", tmp_path / "anim")
    with pytest.raises(ValueError, match="dirección"):
        make.parse("hunter_walk_left_6")
    pygame.init()
    pygame.display.set_mode((1, 1), pygame.HIDDEN)
    sheet = pygame.Surface((300, 100))  # tres celdas, fondo magenta sin transparencia
    sheet.fill((255, 0, 255))
    for i, height in enumerate((80, 60, 70)):  # el segundo fotograma está agachado
        pygame.draw.rect(sheet, (90, 60, 40), (i * 100 + 30, 95 - height, 40, height))
    pygame.image.save(sheet, str(tmp_path / "villager_walk_right_3.png"))
    name, width, height = make.build(tmp_path / "villager_walk_right_3.png")
    strip = pygame.image.load(str(tmp_path / "anim" / f"{name}.png"))
    base = pygame.image.load(str(GAME / "assets" / "villager.png"))
    assert strip.get_size() == (width * 3, height) and height == base.get_height()  # tan alta como la figura
    assert strip.get_at((width + width // 2, 1)).a == 0  # sobre el agachado: el magenta ya es transparente
    for i in range(3):  # los pies, en la misma fila en todos los fotogramas
        assert strip.get_at((i * width + width // 2, height - 1)).a == 255
    assert (tmp_path / "anim" / f"{name}_flash.png").exists()
    transparent = pygame.Surface((100, 100), pygame.SRCALPHA)
    transparent.set_at((0, 0), (255, 255, 255, 1))  # ruido casi invisible del generador
    pygame.draw.rect(transparent, (90, 60, 40, 255), (30, 55, 40, 40))
    pygame.image.save(transparent, str(tmp_path / "villager_hurt_right_1.png"))
    _, _, clean_height = make.build(tmp_path / "villager_hurt_right_1.png")
    assert clean_height == base.get_height()
    pygame.quit()

    monkeypatch.setattr(recursos, "ANIM", str(tmp_path / "anim"))

    def scenario(caceria):
        assert animacion.strip("villager", "walk", "up")["width"] == width  # sin «up», la más parecida
        assert animacion.strip("monk", "walk", "right") is None
        px.graphics.clear(0, 0, 0)
        animacion.draw("villager", "walk", 0.15, 100, 100, 1)
        screen = px.graphics.get_surface()
        assert any(screen.get_at((x, 100 - 5))[:3] != (0, 0, 0) for x in range(90, 110))

    in_hunt(frames, blood, scenario)


def test_all_strips_load_during_a_hunt(frames, blood):
    def scenario(caceria):
        assert len(blood["recursos"].strips) == 112
        for i, kind in enumerate(blood["datos"].ENEMIES):
            caceria.spawn(kind, caceria.hunter["x"] - 105 + i % 4 * 68,
                          caceria.hunter["y"] - 75 + i // 4 * 125)
        for _ in range(180):
            caceria.update(1 / 60)
            px.graphics.clear()
            caceria.draw()

    in_hunt(frames, blood, scenario)


def test_fullscreen_and_the_gamepad_in_menus_and_aiming(frames, blood, monkeypatch):
    """F11 y Opciones ponen la pantalla completa y la recuerdan; la palanca izquierda
    recorre los menús de un paso por empujón; con mando se apunta sin ratón."""
    main, titulo, opciones, estado = blood["main"], blood["titulo"], blood["opciones"], blood["estado"]
    screen = []
    monkeypatch.setattr(px.window, "set_fullscreen", screen.append)
    monkeypatch.setattr(px.window, "get_fullscreen", lambda: bool(screen and screen[-1]))
    axes = {}
    monkeypatch.setattr(px.gamepad, "get_axis", lambda axis, gamepad=1: axes.get(axis, 0.0))

    def menus(caceria):
        h = caceria.hunter
        axes["leftx"] = -1.0          # camina a la izquierda: apunta a la izquierda
        caceria.update_hunter(0.016)
        assert abs(abs(h["aim"]) - math.pi) < 0.05
        axes.clear()
        axes["righty"] = 1.0          # la palanca derecha manda
        caceria.update_hunter(0.016)
        assert abs(h["aim"] - math.pi / 2) < 0.05
        axes.clear()                  # suelta: conserva el último apuntado
        caceria.update_hunter(0.016)
        assert abs(h["aim"] - math.pi / 2) < 0.05
        caceria.mousemoved(0, 0, 1, 1)
        assert caceria.pad_aim is None

        main.keypressed("f11")
        assert screen[-1] is True and estado.settings["fullscreen"] is True
        assert px.save.read("ajustes")["fullscreen"] is True
        px.scene.switch(opciones)
        assert opciones.ITEMS[opciones.selected][0] == "fullscreen"
        opciones.keypressed("return")
        assert screen[-1] is False and estado.settings["fullscreen"] is False

        px.scene.switch(titulo)
        start = titulo.menu["selected"]
        axes["lefty"] = 1.0
        main.update(0.016)
        main.update(0.016)  # mantenida no repite
        assert titulo.menu["selected"] == (start + 1) % len(titulo.menu["items"])
        axes.clear()
        main.update(0.016)
        axes["lefty"] = -1.0
        main.update(0.016)
        assert titulo.menu["selected"] == start
        axes.clear()

    in_hunt(frames, blood, menus)
