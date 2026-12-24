"""Genera los PNG originales de Guardianes del Reino Antiguo.

Sistema visual (todos los guardianes lo cumplen):

- Fotogramas de 32×32 mirando a la derecha, con los pies en la fila 31 y el
  cuerpo centrado en la columna 16.
- Contorno de 1 píxel casi negro, para que se lean sobre el fondo.
- Tres tonos por material (luz, base, sombra); la luz viene de arriba.
- La piel y el metal son comunes; la tela cambia con el bando: azul y oro
  para Luz, granate y plata para Sombra.
- Cada guardián tiene una silueta propia (escudo y penacho, sombrero alto y
  bastón, capucha y arco) para reconocerlo sin color.

Cada archivo es una tira de cuatro fotogramas (128×32): quieto, ataque,
golpeado y derribado. Desde la raíz del repositorio::

    python games/guardianes/assets/hacer_arte.py
"""

from pathlib import Path

import pygame

HERE = Path(__file__).resolve().parent
OUTLINE = (16, 12, 24)
SKIN = ((250, 214, 176), (226, 170, 128), (168, 112, 84))
METAL = ((230, 234, 244), (164, 172, 190), (96, 102, 124))
WOOD = ((176, 120, 70), (128, 82, 46), (84, 52, 30))
BANDOS = {
    "luz": {"tela": ((120, 170, 255), (60, 110, 220), (34, 60, 140)),
            "adorno": ((255, 236, 140), (230, 180, 60), (160, 110, 30)),
            "magia": (140, 230, 255)},
    "sombra": {"tela": ((236, 110, 120), (178, 44, 64), (104, 22, 44)),
               "adorno": ((236, 236, 244), (176, 180, 196), (110, 112, 132)),
               "magia": (255, 140, 230)},
}


def px(img, color, x, y, w=1, h=1):
    pygame.draw.rect(img, color, (x, y, w, h))


def shaded(img, tones, x, y, w, h):
    """Bloque con luz arriba y sombra a la izquierda y abajo."""
    luz, base, sombra = tones
    px(img, sombra, x, y, w, h)
    px(img, base, x + 1, y, w - 1, h - 1)
    px(img, luz, x + 1, y, w - 2, 1)


def piernas(img, x, tela, abiertas):
    sep = 2 if abiertas else 0
    shaded(img, tela, x - 3 - sep, 25, 3, 6)
    shaded(img, tela, x + 1 + sep, 25, 3, 6)
    px(img, WOOD[2], x - 4 - sep, 30, 4, 2)  # botas
    px(img, WOOD[2], x + 1 + sep, 30, 4, 2)


def cabeza(img, x, y):
    shaded(img, SKIN, x - 3, y, 7, 6)
    px(img, OUTLINE, x + 2, y + 2)  # ojo, mirando a la derecha


def guerrera(img, x, b, pose):
    tela, adorno = b["tela"], b["adorno"]
    piernas(img, x, tela, pose == "ataque")
    shaded(img, METAL, x - 4, 15, 9, 10)  # coraza
    px(img, adorno[1], x - 4, 22, 9, 1)   # cinturón
    cabeza(img, x, 9)
    shaded(img, METAL, x - 4, 7, 9, 4)    # casco
    px(img, METAL[2], x + 3, 11, 2, 1)
    shaded(img, tela, x - 6, 3, 4, 5)     # penacho hacia atrás
    # escudo a la izquierda (detrás) y espada a la derecha
    shaded(img, adorno, x - 9, 14, 5, 10)
    px(img, tela[1], x - 8, 17, 3, 4)
    if pose == "ataque":
        shaded(img, SKIN, x + 5, 16, 3, 3)
        px(img, METAL[0], x + 8, 16, 10, 2)   # espada al frente
        px(img, adorno[1], x + 7, 15, 1, 4)
    else:
        shaded(img, SKIN, x + 4, 17, 3, 4)
        px(img, METAL[0], x + 6, 6, 2, 12)    # espada en alto
        px(img, adorno[1], x + 5, 17, 4, 1)


def mago(img, x, b, pose):
    tela, adorno = b["tela"], b["adorno"]
    # túnica larga en vez de piernas
    for i in range(14):
        ancho = 7 + i // 3
        shaded(img, tela, x - ancho // 2, 15 + i, ancho, 1)
    px(img, adorno[1], x - 6, 28, 13, 1)
    px(img, WOOD[2], x - 3, 30, 3, 2)
    px(img, WOOD[2], x + 1, 30, 3, 2)
    px(img, adorno[1], x - 1, 15, 2, 12)   # franja del centro
    cabeza(img, x, 9)
    px(img, adorno[0], x - 2, 14, 6, 2)    # barba
    # sombrero alto y puntiagudo, inclinado hacia atrás
    shaded(img, tela, x - 5, 8, 11, 2)
    for i, (dx, w) in enumerate([(-3, 7), (-3, 6), (-4, 5), (-4, 4), (-5, 3), (-6, 3), (-7, 2)]):
        shaded(img, tela, x + dx, 7 - i, w, 1)
    px(img, adorno[1], x - 3, 7, 7, 1)
    # bastón con orbe
    sx = x + 7 if pose != "ataque" else x + 9
    px(img, WOOD[1], sx, 8 if pose != "ataque" else 10, 1, 22)
    shaded(img, SKIN, sx - 2, 18, 3, 3)
    px(img, b["magia"], sx - 1, 5 if pose != "ataque" else 6, 3, 3)
    if pose == "ataque":
        px(img, (255, 255, 255), sx, 7)
        px(img, b["magia"], sx + 3, 5, 2, 1)
        px(img, b["magia"], sx + 3, 9, 2, 1)


def arquera(img, x, b, pose):
    tela, adorno = b["tela"], b["adorno"]
    piernas(img, x, tela, pose == "ataque")
    shaded(img, tela, x - 4, 15, 8, 10)    # túnica
    px(img, WOOD[1], x - 4, 22, 8, 1)
    shaded(img, WOOD, x - 7, 12, 3, 9)     # carcaj a la espalda
    px(img, adorno[0], x - 7, 10, 1, 2)
    px(img, adorno[0], x - 5, 10, 1, 2)
    cabeza(img, x, 9)
    # capucha
    shaded(img, tela, x - 4, 7, 8, 3)
    px(img, tela[2], x - 4, 10, 2, 5)
    px(img, tela[1], x - 6, 9, 2, 2)
    # arco curvo al frente
    bx = x + 7 if pose != "ataque" else x + 8
    for y, dx in zip(range(9, 26), [0, 1, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 2, 1, 0]):
        px(img, WOOD[0] if y < 17 else WOOD[1], bx + dx, y)
    px(img, METAL[0], bx, 10, 1, 15)       # cuerda
    shaded(img, SKIN, bx + 1, 16, 3, 3)
    if pose == "ataque":
        px(img, WOOD[2], bx - 6, 17, 12, 1)  # flecha tensada
        px(img, METAL[0], bx + 6, 16, 2, 3)
        shaded(img, SKIN, bx - 6, 16, 3, 3)


DIBUJOS = {"guerrera": guerrera, "mago": mago, "arquera": arquera}


def contorno(img):
    """Cada píxel vacío que toca uno lleno se pinta de color oscuro."""
    out = img.copy()
    w, h = img.get_size()
    for x in range(w):
        for y in range(h):
            if img.get_at((x, y)).a:
                continue
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < w and 0 <= ny < h and img.get_at((nx, ny)).a:
                    out.set_at((x, y), OUTLINE)
                    break
    return out


def fotograma(nombre, bando, pose):
    img = pygame.Surface((32, 32), pygame.SRCALPHA)
    x = 16 + (2 if pose == "ataque" else -2 if pose == "golpeado" else 0)
    DIBUJOS[nombre](img, x, BANDOS[bando], pose)
    if pose == "golpeado":
        img = pygame.transform.rotate(img, 8)  # echado hacia atrás
        recorte = pygame.Surface((32, 32), pygame.SRCALPHA)
        recorte.blit(img, ((32 - img.get_width()) // 2, 32 - img.get_height() + 1))
        img = recorte
    return contorno(img)


def derribado(nombre, bando):
    """Tumbado de espaldas sobre el suelo."""
    de_pie = pygame.Surface((32, 32), pygame.SRCALPHA)
    DIBUJOS[nombre](de_pie, 16, BANDOS[bando], "quieto")
    tumbado = pygame.transform.rotate(de_pie, 90)
    img = pygame.Surface((32, 32), pygame.SRCALPHA)
    img.blit(tumbado, (-2, 6))  # los pies no tocan el borde
    return contorno(img)


def main():
    pygame.init()
    for nombre in DIBUJOS:
        for bando in BANDOS:
            tira = pygame.Surface((128, 32), pygame.SRCALPHA)
            for i, pose in enumerate(("quieto", "ataque", "golpeado")):
                tira.blit(fotograma(nombre, bando, pose), (32 * i, 0))
            tira.blit(derribado(nombre, bando), (96, 0))
            pygame.image.save(tira, str(HERE / f"{nombre}_{bando}.png"))
    print("6 tiras guardadas en", HERE)


if __name__ == "__main__":
    main()
