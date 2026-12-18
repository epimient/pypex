"""Prepara las imágenes de The Blood Hunt a partir de las láminas de arte.

Las láminas de ``docs/blood`` (en la raíz del repositorio) son ilustraciones grandes: una pose por figura,
bordes semitransparentes y franjas de color alrededor. Este programa recorta
cada figura, limpia la transparencia (cada píxel queda opaco o transparente),
la reduce al tamaño del juego y guarda además una versión blanca para el
destello al recibir un golpe. Los efectos de las armas conservan su brillo.

    python games/blood/assets/make_sprites.py

Solo hace falta volver a ejecutarlo si cambian las láminas.
"""

from pathlib import Path

import pygame

HERE = Path(__file__).resolve().parent
ART = HERE.parents[2] / "docs" / "blood"  # fuera del juego: pypex export no las lleva

# Figuras: (lámina, recorte x, y, ancho, alto, escala). Una escala por familia
# conserva las proporciones de la lámina: el desollado es más grande que un
# aldeano, y el cazador, un poco más que cualquiera de ellos.
HUNTER = 0.16
CREATURE = 0.105
FIGURES = {
    "hunter_sword": ("assets_powers.png", (40, 220, 248, 216), HUNTER),
    "hunter_crossbow": ("assets_powers.png", (504, 220, 236, 216), HUNTER),
    "villager": ("bestiario.png", (96, 68, 232, 264), CREATURE),
    "villager_woman": ("bestiario.png", (424, 64, 236, 256), CREATURE),
    "monk": ("bestiario.png", (768, 52, 252, 284), CREATURE),
    "crawler": ("bestiario.png", (1104, 104, 280, 228), CREATURE),
    "stalker": ("bestiario.png", (52, 400, 280, 240), CREATURE),
    "flayed": ("bestiario.png", (384, 356, 308, 320), CREATURE),
    "bat": ("bestiario.png", (736, 416, 300, 172), CREATURE),
    "baron": ("bestiario.png", (36, 728, 272, 320), CREATURE),
}
# Efectos de las armas: se dibujan sumando luz, así que guardan el brillo.
EFFECTS = {
    "slash": ("assets_powers.png", (312, 268, 116, 180), HUNTER * 1.25),
    "bolt": ("assets_powers.png", (780, 324, 160, 44), HUNTER),
}
# Piezas de la maqueta para el HUD (ya tienen su marco).
HUD = {
    "portrait": ("juego.png", (10, 0, 125, 125), 0.36),
    "icon_sword": ("juego.png", (22, 858, 62, 62), 0.42),
    "icon_crossbow": ("juego.png", (94, 858, 62, 62), 0.42),
    "icon_skull": ("juego.png", (1552, 30, 34, 34), 0.42),
}


def crisp(surface, scale, threshold=128):
    """Reduce y deja cada píxel opaco o transparente: sin halos sobre el suelo."""
    size = (max(1, round(surface.get_width() * scale)), max(1, round(surface.get_height() * scale)))
    clean = surface.copy()
    for y in range(clean.get_height()):  # sin bordes de color antes de reducir
        for x in range(clean.get_width()):
            r, g, b, a = clean.get_at((x, y))
            if a < 160:
                clean.set_at((x, y), (0, 0, 0, 0))
    small = pygame.transform.smoothscale(clean, size)
    for y in range(size[1]):
        for x in range(size[0]):
            r, g, b, a = small.get_at((x, y))
            small.set_at((x, y), (r, g, b, 255) if a >= threshold else (0, 0, 0, 0))
    return trim(small)


def outline(surface, rgb=(18, 10, 14)):
    """Un borde oscuro de 1 px alrededor: la figura se separa del empedrado."""
    w, h = surface.get_size()
    out = pygame.Surface((w + 2, h + 2), pygame.SRCALPHA)
    out.blit(surface, (1, 1))
    solid = {(x, y) for y in range(h + 2) for x in range(w + 2) if out.get_at((x, y)).a}
    for x, y in solid:
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w + 2 and 0 <= ny < h + 2 and (nx, ny) not in solid:
                out.set_at((nx, ny), (*rgb, 255))
    return out


def trim(surface):
    box = surface.get_bounding_rect()
    return surface.subsurface(box).copy()


def flash(surface):
    """La misma figura, blanca: se dibuja un instante al recibir un golpe."""
    white = surface.copy()
    for y in range(white.get_height()):
        for x in range(white.get_width()):
            if white.get_at((x, y)).a:
                white.set_at((x, y), (255, 255, 255, 255))
    return white


def glow(surface, scale):
    """Efecto de luz: sin el borde rojo de la lámina y con el brillo suave."""
    size = (max(1, round(surface.get_width() * scale)), max(1, round(surface.get_height() * scale)))
    small = pygame.transform.smoothscale(surface, size)
    for y in range(size[1]):
        for x in range(size[0]):
            r, g, b, a = small.get_at((x, y))
            if r > g * 2.2 and r > b * 2.2:  # la franja roja del recorte
                r, g = int(r * 0.6), int(g * 0.9)
            small.set_at((x, y), (r * a // 255, g * a // 255, b * a // 255, 255))  # luz sobre negro
    return small


def circle_mask(surface):
    """El retrato es redondo: fuera del marco, transparente."""
    w, h = surface.get_size()
    cx, cy, r2 = (w - 1) / 2, (h - 1) / 2, (min(w, h) / 2) ** 2
    for y in range(h):
        for x in range(w):
            if (x - cx) ** 2 + (y - cy) ** 2 > r2:
                surface.set_at((x, y), (0, 0, 0, 0))
    return surface


def main():
    pygame.init()
    pygame.display.set_mode((1, 1), pygame.HIDDEN)
    sheets = {}

    def piece(sheet, box):
        if sheet not in sheets:
            sheets[sheet] = pygame.image.load(ART / sheet).convert_alpha()
        return sheets[sheet].subsurface(box)

    for name, (sheet, box, scale) in FIGURES.items():
        image = outline(crisp(piece(sheet, box), scale))
        pygame.image.save(image, HERE / f"{name}.png")
        pygame.image.save(flash(image), HERE / f"{name}_flash.png")
    for name, (sheet, box, scale) in EFFECTS.items():
        pygame.image.save(glow(piece(sheet, box), scale), HERE / f"{name}.png")
    for name, (sheet, box, scale) in HUD.items():
        source = piece(sheet, box)
        size = (round(box[2] * scale), round(box[3] * scale))
        image = pygame.transform.smoothscale(source, size).convert_alpha()
        if name == "portrait":
            image = circle_mask(image)
        pygame.image.save(image, HERE / f"{name}.png")

    # Fondo del menú: la ilustración, con el logotipo, sin el menú que trae
    # dibujado (el juego escribe el suyo).
    title = pygame.image.load(ART / "inicio.png").convert()
    title.fill(title.get_at((40, 600)), (0, 535, 620, 406))
    pygame.image.save(pygame.transform.smoothscale(title, (640, 360)), HERE / "title.png")

    # Luz: un degradado redondo que suma claridad sobre la oscuridad.
    light = pygame.Surface((128, 128))
    for y in range(128):
        for x in range(128):
            d = min(1.0, ((x - 63.5) ** 2 + (y - 63.5) ** 2) ** 0.5 / 64)
            v = int(255 * (1 - d) ** 1.6)
            light.set_at((x, y), (v, v, v))
    pygame.image.save(light, HERE / "light.png")
    print("Imágenes generadas en", HERE)


if __name__ == "__main__":
    main()
