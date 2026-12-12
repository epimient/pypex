"""Reglas e integración del juego de referencia con la API pública."""

import pygame
import pytest

from games.invaders import config
from games.invaders.entities import Bullet
from games.invaders.main import build_game
from games.invaders.scenes import PlayScene, ResultScene
from pypex._pygame import Media


def test_reference_rules_match_the_approved_design():
    assert config.ENEMY_ROWS * config.ENEMY_COLUMNS == 32
    assert [config.points_for_row(row) for row in range(4)] == [40, 30, 20, 10]
    assert sum(config.points_for_row(row) * 8 for row in range(4)) == 800
    assert config.formation_speed(0) == 40
    assert config.formation_speed(32) == pytest.approx(120)
    assert config.fire_interval(0) == pytest.approx(1.2)
    assert config.fire_interval(32) == pytest.approx(0.5)
    assert len(config.star_positions()) == 80


def test_game_enters_play_after_start_action_and_closes(monkeypatch):
    events = iter(
        [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE)],
            [],
        ]
    )
    monkeypatch.setattr(Media, "poll_events", lambda self: next(events))
    monkeypatch.setattr(Media, "tick", lambda self: 0.016)
    starts: list[PlayScene] = []
    original_start = PlayScene.start

    def track_start(scene):
        original_start(scene)
        starts.append(scene)

    monkeypatch.setattr(PlayScene, "start", track_start)
    game = build_game(frames=3)
    session = game._initial_scene.session
    game.run()

    assert len(starts) == 1
    assert len(starts[0].enemies) == 32
    assert starts[0].player is not None
    assert session.frames == 3
    assert pygame.get_init() is False


def test_last_enemy_hit_opens_result_and_start_restarts(monkeypatch):
    events = iter(
        [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE)],
            [],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [],
        ]
    )
    monkeypatch.setattr(Media, "poll_events", lambda self: next(events))
    monkeypatch.setattr(Media, "tick", lambda self: 0.016)
    original_update = PlayScene.update
    starts: list[PlayScene] = []
    results: list[ResultScene] = []
    result_scores: list[int] = []
    original_start = PlayScene.start
    original_result_start = ResultScene.start

    def track_start(scene):
        original_start(scene)
        starts.append(scene)

    def track_result(scene):
        original_result_start(scene)
        results.append(scene)
        result_scores.append(scene.session.score)

    def hit_last_enemy(scene, dt):
        original_update(scene, dt)
        if scene.session.frames != 2:
            return
        target = scene.enemies[0]
        for enemy in scene.enemies[1:]:
            scene.remove(enemy)
        scene.enemies[:] = [target]
        bullet = Bullet(target.position.x + 4, target.position.y + 4, scene._player_shot, friendly=True)
        scene.player_bullet = bullet
        scene.add(bullet)
        scene.resolve_bullet(bullet)

    monkeypatch.setattr(PlayScene, "start", track_start)
    monkeypatch.setattr(PlayScene, "update", hit_last_enemy)
    monkeypatch.setattr(ResultScene, "start", track_result)
    game = build_game(frames=5)
    session = game._initial_scene.session
    game.run()

    assert len(results) == 1 and results[0].victory
    assert result_scores == [40]
    assert len(starts) == 2
    assert session.score == 0
    assert session.lives == 3
    assert session.destroyed == 0


def test_movement_one_active_shot_and_invulnerability(monkeypatch):
    events = iter(
        [
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [
                pygame.event.Event(pygame.KEYUP, key=pygame.K_SPACE),
                pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT),
            ],
            [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)],
            [],
        ]
    )
    monkeypatch.setattr(Media, "poll_events", lambda self: next(events))
    monkeypatch.setattr(Media, "tick", lambda self: 0.1)
    starts: list[PlayScene] = []
    original_start = PlayScene.start
    original_update = PlayScene.update

    def track_start(scene):
        original_start(scene)
        starts.append(scene)

    def receive_two_hits(scene, dt):
        original_update(scene, dt)
        if scene.session.frames not in (2, 3):
            return
        assert scene.player is not None and scene._enemy_shot is not None
        bullet = Bullet(
            scene.player.position.x + 8,
            scene.player.position.y + 8,
            scene._enemy_shot,
            friendly=False,
        )
        scene.enemy_bullets.append(bullet)
        scene.add(bullet)
        scene.resolve_bullet(bullet)

    monkeypatch.setattr(PlayScene, "start", track_start)
    monkeypatch.setattr(PlayScene, "update", receive_two_hits)
    game = build_game(frames=4)
    session = game._initial_scene.session
    game.run()

    scene = starts[0]
    assert scene.player is not None and scene.player.position.x > 304
    assert len([entity for entity in scene.entities if isinstance(entity, Bullet) and entity.friendly]) == 1
    assert session.lives == 2
    assert scene.player.invulnerable > 0
