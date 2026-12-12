"""Nave, enemigos y proyectiles del juego de referencia."""

from __future__ import annotations

from typing import TYPE_CHECKING

from pypex import Entity, Rect, Sprite

from . import config

if TYPE_CHECKING:
    from .scenes import PlayScene


class Player(Entity):
    """Nave controlada mediante acciones, con invulnerabilidad temporal."""

    def __init__(self, sprite: Sprite) -> None:
        super().__init__((config.WIDTH - 32) / 2, config.PLAYER_Y)
        self.sprite = sprite
        self.invulnerable = 0.0
        self._blink_time = 0.0

    def hitbox(self) -> Rect:
        return Rect(self.position.x + 4, self.position.y + 6, 24, 20)

    def update(self, dt: float) -> None:
        assert self.game is not None and self.scene is not None
        axis = int(self.game.input.is_pressed("right")) - int(
            self.game.input.is_pressed("left")
        )
        self.position.x = min(
            max(self.position.x + axis * config.PLAYER_SPEED * dt, 0),
            config.WIDTH - self.sprite.width,
        )
        if self.invulnerable > 0:
            self.invulnerable = max(0.0, self.invulnerable - dt)
            self._blink_time += dt
        if self.game.input.is_pressed("shoot"):
            scene: PlayScene = self.scene  # type: ignore[assignment]
            scene.fire_player()

    def draw(self) -> None:
        assert self.game is not None
        if self.invulnerable > 0 and int(self._blink_time * 10) % 2:
            return
        self.game.graphics.draw(self.sprite, self.position.x, self.position.y)

    def reset_after_hit(self) -> None:
        self.position.x = (config.WIDTH - self.sprite.width) / 2
        self.invulnerable = 1.0
        self._blink_time = 0.0


class Enemy(Entity):
    """Invasor de una fila y una columna de la formación."""

    def __init__(self, row: int, column: int, sprite: Sprite) -> None:
        super().__init__(
            config.ENEMY_START_X + column * config.ENEMY_STEP_X,
            config.ENEMY_START_Y + row * config.ENEMY_STEP_Y,
        )
        self.row = row
        self.column = column
        self.sprite = sprite

    def hitbox(self) -> Rect:
        return Rect(self.position.x + 2, self.position.y + 3, 20, 18)

    def draw(self) -> None:
        assert self.game is not None
        self.game.graphics.draw(self.sprite, self.position.x, self.position.y)


class Bullet(Entity):
    """Proyectil propio o enemigo, con colisión rectangular."""

    def __init__(self, x: float, y: float, sprite: Sprite, *, friendly: bool) -> None:
        super().__init__(x, y)
        self.sprite = sprite
        self.friendly = friendly

    def hitbox(self) -> Rect:
        return Rect(self.position.x, self.position.y, self.sprite.width, self.sprite.height)

    def update(self, dt: float) -> None:
        assert self.scene is not None
        scene: PlayScene = self.scene  # type: ignore[assignment]
        speed = (
            -config.PLAYER_BULLET_SPEED
            if self.friendly
            else config.ENEMY_BULLET_SPEED
        )
        self.position.y += speed * dt
        if self.position.y < -self.sprite.height or self.position.y > config.HEIGHT:
            scene.remove_bullet(self)
        else:
            scene.resolve_bullet(self)

    def draw(self) -> None:
        assert self.game is not None
        self.game.graphics.draw(self.sprite, self.position.x, self.position.y)
