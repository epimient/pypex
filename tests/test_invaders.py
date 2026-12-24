# SPDX-FileCopyrightText: 2026 Eduardo Pimienta León
# SPDX-License-Identifier: MPL-2.0
"""Reglas e integración del juego de referencia con la API pública."""

import pytest

import pypex as px
from games.invaders import main as invaders

from .conftest import key


def test_reference_rules_match_the_approved_design():
    assert invaders.ENEMY_ROWS * invaders.ENEMY_COLUMNS == 32
    assert [invaders.points_for_row(row) for row in range(4)] == [40, 30, 20, 10]
    assert invaders.formation_speed(0) == 40
    assert invaders.formation_speed(32) == pytest.approx(120)
    assert invaders.fire_interval(0) == pytest.approx(1.2)
    assert invaders.fire_interval(32) == pytest.approx(0.5)
    assert len(invaders.STARS) == 80


def play(frames, events, hook=None, dt=0.016):
    """Juega con eventos simulados; ``hook(n)`` corre tras cada update."""
    count = 0

    def update(dt):
        nonlocal count
        invaders.update(dt)
        count += 1
        if hook:
            hook(count)

    invaders.state = "start"
    frames(events, dt=dt)
    px.run(game={**vars(invaders), "update": update})


def test_space_starts_a_game_with_full_formation(frames):
    play(frames, [[key("space")], [key("space", down=False)]])
    assert invaders.state == "play"
    assert len(invaders.enemies) == 32
    assert invaders.lives == 3


def test_last_enemy_hit_wins_and_restart_waits_for_the_result(frames):
    results = []

    def hit_last_enemy(frame):
        if frame == 2:
            target = invaders.enemies[0]
            invaders.enemies[:] = [target]
            invaders.bullet = {"x": target["x"] + 4, "y": target["y"] + 4}
            invaders.check_player_bullet()
        if frame == 3:
            results.append((invaders.state, invaders.won, invaders.score))

    # Fotograma 4: Espacio demasiado pronto, se ignora. Tras 1 s, reinicia.
    waiting = [[] for _ in range(70)]
    play(
        frames,
        [[key("space")], [key("space", down=False)], [], [key("space")],
         [key("space", down=False)], *waiting, [key("space")], []],
        hook=hit_last_enemy,
    )
    assert results == [("result", True, 40)]
    assert invaders.state == "play"
    assert (invaders.score, invaders.lives, invaders.destroyed) == (0, 3, 0)


def test_space_right_after_the_end_does_not_skip_the_result(frames):
    def lose_at_once(frame):
        if frame == 2:
            invaders.finish(victory=False)

    play(frames, [[key("space")], [], [key("space", down=False)], [key("space")], []],
         hook=lose_at_once)
    assert invaders.state == "result"


def test_movement_one_shot_and_invulnerability(frames):
    shots = []

    def two_hits(frame):
        if invaders.bullet is not None:
            shots.append(id(invaders.bullet))
        if frame in (2, 3):
            shot = {"x": invaders.player["x"] + 8, "y": invaders.player["y"] + 8}
            invaders.enemy_bullets.append(shot)
            invaders.check_enemy_bullets()

    play(
        frames,
        [
            [key("space")],
            [key("space", down=False), key("right")],
            [key("space")],
            [],
        ],
        hook=two_hits,
        dt=0.1,
    )
    assert len(set(shots)) == 1  # una sola bala propia a la vez
    assert invaders.lives == 2  # el segundo impacto llega con invulnerabilidad
    assert invaders.player["invulnerable"] > 0


def test_hit_while_another_shot_leaves_the_screen_does_not_crash(frames):
    """Antes: ValueError al borrar una bala de una lista ya vaciada."""

    def two_shots(frame):
        if frame == 2:
            hit = {"x": invaders.player["x"] + 8, "y": invaders.player["y"] + 8}
            leaving = {"x": 10, "y": invaders.HEIGHT - 1}
            invaders.enemy_bullets[:] = [hit, leaving]
            invaders.move_bullets(0.016)

    play(frames, [[key("space")], [], []], hook=two_shots)
    assert invaders.lives == 2
    assert invaders.enemy_bullets == []


def test_fast_bullet_does_not_pass_through_an_enemy(frames):
    """A 10 FPS la bala avanza 33 px, más que la altura combinada de 30 px."""

    def tunnel(frame):
        if frame == 2:
            target = invaders.enemies[0]
            invaders.enemies[:] = [target]
            invaders.bullet = {"x": target["x"] + 10, "y": target["y"] + 22}
            invaders.move_bullets(0.1)

    play(frames, [[key("space")], [], []], hook=tunnel)
    assert invaders.destroyed == 1


def test_formation_is_centred_with_48_px_columns(frames):
    play(frames, [[key("space")]])
    xs = sorted({enemy["x"] for enemy in invaders.enemies})
    assert [b - a for a, b in zip(xs, xs[1:])] == pytest.approx([48] * 7)
    # Al empezar, el margen izquierdo y el derecho son iguales.
    right_edge = invaders.ENEMY_START_X + 7 * 48 + invaders.ENEMY_SIZE
    assert invaders.ENEMY_START_X == invaders.WIDTH - right_edge == 140


def test_formation_crossing_the_defense_line_loses(frames):
    def push_down(frame):
        if frame == 2:
            for enemy in invaders.enemies:
                enemy["y"] = invaders.DEFENSE_LINE

    play(frames, [[key("space")], [], []], hook=push_down)
    assert (invaders.state, invaders.won) == ("result", False)


def test_shooting_plays_the_shoot_sound(frames):
    heard = []

    def listen(frame):
        if frame == 2:
            heard.append(invaders.sounds["shoot"].is_playing())

    play(frames, [[key("space")], [key("space", down=False)], [key("space")], []], hook=listen)
    assert heard == [True]


def test_the_record_is_saved_when_a_game_ends_and_loaded_next_time(frames, save_folder):
    def win_with_40_points(frame):
        if frame == 2:
            target = invaders.enemies[0]
            invaders.enemies[:] = [target]
            invaders.bullet = {"x": target["x"] + 4, "y": target["y"] + 4}
            invaders.check_player_bullet()

    play(frames, [[key("space")], [], [], []], win_with_40_points)
    assert (invaders.state, invaders.score, invaders.new_record) == ("result", 40, True)
    assert (save_folder / "record").read_text(encoding="utf-8").strip() == "40"

    invaders.record = 0
    play(frames, [[]])  # al cargar, lee el récord guardado
    assert invaders.record == 40


def test_a_damaged_record_file_does_not_stop_the_game(frames, save_folder):
    save_folder.mkdir()
    (save_folder / "record").write_text("{roto", encoding="utf-8")
    play(frames, [[]])
    assert invaders.record == 0
    (save_folder / "record").write_text('"mucho"', encoding="utf-8")
    play(frames, [[]])
    assert invaders.record == 0


def test_a_destroyed_enemy_and_a_hit_ship_throw_sparks(frames):
    """Desde 0.15: chispas al destruir un invasor y al perder una vida; se apagan solas."""
    counts = []

    def hit(frame):
        if frame == 2:
            target = invaders.enemies[0]
            invaders.bullet = {"x": target["x"] + 4, "y": target["y"] + 4}
            invaders.check_player_bullet()
            counts.append(invaders.sparks.count())
            invaders.hit_player()
            counts.append(invaders.sparks.count())
        if frame == 60:
            counts.append(invaders.sparks.count())

    play(frames, [[key("space")], [key("space", down=False)]] + [[]] * 60, hook=hit)
    assert counts == [24, 64, 0]
