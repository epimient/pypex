"""Pantallas y reglas de Invasores de PyPex."""

from __future__ import annotations

from dataclasses import dataclass

from pypex import Font, Scene, Sprite

from . import config
from .entities import Bullet, Enemy, Player


@dataclass
class Session:
    """Estado de una ejecución; el límite de fotogramas sirve para pruebas."""

    frame_limit: int | None = None
    frames: int = 0
    score: int = 0
    lives: int = 3
    destroyed: int = 0

    def advance(self, scene: Scene) -> None:
        self.frames += 1
        if self.frame_limit is not None and self.frames >= self.frame_limit:
            assert scene.game is not None
            scene.game.quit()

    def reset_round(self) -> None:
        self.score = 0
        self.lives = 3
        self.destroyed = 0


class GameScene(Scene):
    """Funciones compartidas por las tres pantallas."""

    def __init__(self, session: Session) -> None:
        super().__init__()
        self.session = session
        self.font: Font | None = None

    def start(self) -> None:
        assert self.game is not None
        self.font = self.game.graphics.new_font(size=28)

    def tick(self) -> bool:
        """Cuenta el fotograma y atiende la acción de salida."""
        assert self.game is not None
        self.session.advance(self)
        if self.game.input.just_pressed("quit"):
            self.game.quit()
            return True
        return False

    def centered_text(self, text: str, y: int, *, color: tuple[float, float, float]) -> None:
        assert self.game is not None and self.font is not None
        graphics = self.game.graphics
        graphics.set_color(*color)
        graphics.set_font(self.font)
        width, _ = self.font.measure(text)
        graphics.print(text, (config.WIDTH - width) / 2, y)


class StartScene(GameScene):
    """Portada con controles y comienzo por acción configurada."""

    def update(self, dt: float) -> None:
        if self.tick():
            return
        assert self.game is not None
        if self.game.input.just_pressed("start"):
            self.session.reset_round()
            self.game.change_scene(PlayScene(self.session))

    def draw(self) -> None:
        self.centered_text("INVASORES DE PYPEX", 120, color=(0.3, 0.9, 1.0))
        self.centered_text("Mueve: flechas o A / D", 205, color=(1.0, 1.0, 1.0))
        self.centered_text("Dispara: Espacio", 245, color=(1.0, 1.0, 1.0))
        self.centered_text("Pulsa Espacio para empezar", 325, color=(1.0, 0.8, 0.3))


class PlayScene(GameScene):
    """Partida de una formación, sin barreras, audio ni persistencia."""

    def __init__(self, session: Session) -> None:
        super().__init__(session)
        self.player: Player | None = None
        self.enemies: list[Enemy] = []
        self.player_bullet: Bullet | None = None
        self.enemy_bullets: list[Bullet] = []
        self._player_shot: Sprite | None = None
        self._enemy_shot: Sprite | None = None
        self._direction = 1
        self._fire_timer = 0.0
        self._next_column = 0
        self._finished = False

    def start(self) -> None:
        super().start()
        assert self.game is not None
        graphics = self.game.graphics
        player_sprite = graphics.new_sprite("assets/player.png")
        enemy_sprites = (
            graphics.new_sprite("assets/enemy_top.png"),
            graphics.new_sprite("assets/enemy_mid.png"),
            graphics.new_sprite("assets/enemy_mid.png"),
            graphics.new_sprite("assets/enemy_bottom.png"),
        )
        self._player_shot = graphics.new_sprite("assets/bullet_player.png")
        self._enemy_shot = graphics.new_sprite("assets/bullet_enemy.png")
        self.player = Player(player_sprite)
        self.add(self.player)
        for row in range(config.ENEMY_ROWS):
            for column in range(config.ENEMY_COLUMNS):
                enemy = Enemy(row, column, enemy_sprites[row])
                self.enemies.append(enemy)
                self.add(enemy)

    def update(self, dt: float) -> None:
        if self.tick() or self._finished:
            return
        if not self.enemies:
            self.finish(victory=True)
            return
        self._move_formation(dt)
        if any(
            enemy.position.y + config.ENEMY_HEIGHT >= config.DEFENSE_LINE
            for enemy in self.enemies
        ):
            self.finish(victory=False)
            return
        self._fire_timer += dt
        if self._fire_timer >= config.fire_interval(self.session.destroyed):
            self._fire_timer = 0.0
            self._fire_enemy()

    def _move_formation(self, dt: float) -> None:
        left = min(enemy.position.x for enemy in self.enemies)
        right = max(enemy.position.x + config.ENEMY_WIDTH for enemy in self.enemies)
        step = self._direction * config.formation_speed(self.session.destroyed) * dt
        if left + step < 0 or right + step > config.WIDTH:
            self._direction *= -1
            for enemy in self.enemies:
                enemy.position.y += 16
        else:
            for enemy in self.enemies:
                enemy.position.x += step

    def _fire_enemy(self) -> None:
        if len(self.enemy_bullets) >= config.MAX_ENEMY_BULLETS:
            return
        assert self._enemy_shot is not None
        bottom_by_column: dict[int, Enemy] = {}
        for enemy in self.enemies:
            current = bottom_by_column.get(enemy.column)
            if current is None or enemy.row > current.row:
                bottom_by_column[enemy.column] = enemy
        columns = sorted(bottom_by_column)
        if not columns:
            return
        column = columns[self._next_column % len(columns)]
        self._next_column += 1
        enemy = bottom_by_column[column]
        bullet = Bullet(
            enemy.position.x + 9,
            enemy.position.y + config.ENEMY_HEIGHT,
            self._enemy_shot,
            friendly=False,
        )
        self.enemy_bullets.append(bullet)
        self.add(bullet)

    def fire_player(self) -> None:
        if self.player_bullet is not None or self._finished:
            return
        assert self.player is not None and self._player_shot is not None
        bullet = Bullet(
            self.player.position.x + 14,
            self.player.position.y - self._player_shot.height,
            self._player_shot,
            friendly=True,
        )
        self.player_bullet = bullet
        self.add(bullet)

    def remove_bullet(self, bullet: Bullet) -> None:
        if bullet.friendly:
            if self.player_bullet is not bullet:
                return
            self.player_bullet = None
        elif bullet in self.enemy_bullets:
            self.enemy_bullets.remove(bullet)
        else:
            return
        self.remove(bullet)

    def resolve_bullet(self, bullet: Bullet) -> None:
        if self._finished:
            return
        if bullet.friendly:
            for enemy in self.enemies:
                if bullet.hitbox().overlaps(enemy.hitbox()):
                    self.enemies.remove(enemy)
                    self.remove(enemy)
                    self.remove_bullet(bullet)
                    self.session.destroyed += 1
                    self.session.score += config.points_for_row(enemy.row)
                    if not self.enemies:
                        self.finish(victory=True)
                    return
        else:
            assert self.player is not None
            if bullet.hitbox().overlaps(self.player.hitbox()):
                self.remove_bullet(bullet)
                if self.player.invulnerable == 0:
                    self.session.lives -= 1
                    for other in tuple(self.enemy_bullets):
                        self.remove_bullet(other)
                    self.player.reset_after_hit()
                    if self.session.lives == 0:
                        self.finish(victory=False)

    def finish(self, *, victory: bool) -> None:
        if self._finished:
            return
        self._finished = True
        assert self.game is not None
        self.game.change_scene(ResultScene(self.session, victory=victory))

    def draw(self) -> None:
        assert self.game is not None and self.font is not None
        graphics = self.game.graphics
        graphics.set_color(0.35, 0.4, 0.55)
        for x, y in config.star_positions():
            graphics.rectangle("fill", x, y, 1, 1)
        graphics.set_color(1.0, 1.0, 1.0)
        graphics.set_font(self.font)
        graphics.print(f"Puntos: {self.session.score}", 16, 10)
        graphics.print(f"Vidas: {self.session.lives}", 485, 10)


class ResultScene(GameScene):
    """Victoria o derrota, con reinicio sin estado persistente."""

    def __init__(self, session: Session, *, victory: bool) -> None:
        super().__init__(session)
        self.victory = victory

    def update(self, dt: float) -> None:
        if self.tick():
            return
        assert self.game is not None
        if self.game.input.just_pressed("start"):
            self.session.reset_round()
            self.game.change_scene(PlayScene(self.session))

    def draw(self) -> None:
        title = "VICTORIA" if self.victory else "DERROTA"
        self.centered_text(title, 135, color=(0.3, 1.0, 0.7) if self.victory else (1.0, 0.4, 0.4))
        self.centered_text(f"Puntos: {self.session.score}", 215, color=(1.0, 1.0, 1.0))
        self.centered_text(f"Vidas: {self.session.lives}", 255, color=(1.0, 1.0, 1.0))
        self.centered_text("Pulsa Espacio para reiniciar", 330, color=(1.0, 0.8, 0.3))
