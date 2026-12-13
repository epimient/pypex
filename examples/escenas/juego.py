"""Escena de la partida: recoger monedas antes de que se acabe el tiempo."""

import random

import pausa
import pypex as px
import resultado

SPEED = 220


def enter(segundos):
    """Cada vez que empieza una partida; «segundos» llega de switch()."""
    global x, y, coins, points, time_left
    x, y = 300, 220
    coins = [new_coin() for _ in range(5)]
    points, time_left = 0, segundos


def new_coin():
    return px.Rect(random.randrange(20, 600), random.randrange(40, 440), 16, 16)


def update(dt):
    global x, y, points, time_left
    if px.keyboard.is_down("left"):
        x -= SPEED * dt
    if px.keyboard.is_down("right"):
        x += SPEED * dt
    if px.keyboard.is_down("up"):
        y -= SPEED * dt
    if px.keyboard.is_down("down"):
        y += SPEED * dt
    player = px.Rect(x, y, 24, 24)
    for coin in coins[:]:
        if player.overlaps(coin):
            coins.remove(coin)
            coins.append(new_coin())
            points += 1
    time_left -= dt
    if time_left <= 0:
        px.scene.switch(resultado, points)


def keypressed(key):
    if key == "escape":
        px.scene.push(pausa)   # la partida se queda debajo, congelada


def draw():
    px.graphics.set_color(1, 0.8, 0.2)
    for coin in coins:
        px.graphics.circle("fill", coin.x + 8, coin.y + 8, 8)
    px.graphics.set_color(0.4, 0.7, 1)
    px.graphics.rectangle("fill", x, y, 24, 24)
    px.graphics.set_color(1, 1, 1)
    px.graphics.print(f"Monedas: {points}   Tiempo: {max(time_left, 0):.0f}", 10, 10)
