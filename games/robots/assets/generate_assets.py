"""Genera los PNG originales de Noche de titanes.

Sistema visual (todos los robots lo cumplen):

- Lienzo de 32×32 por fotograma, mirando a la derecha, con el suelo en la
  fila 31 y el cuerpo centrado en la columna 16. Nada toca los lados: el
  contorno siempre cabe.
- Contorno de 1 píxel casi negro alrededor de todo, para que se lean sobre
  el desguace de noche.
- Cada pintura tiene tres tonos (luz, base, sombra); la luz viene de arriba a
  la derecha (la luna). El metal comparte tres grises en todos los robots.
- Cada robot tiene una silueta propia: orugas, piernas finas, pies enormes o
  hélice, para reconocerlo sin color.

Cada robot es una tira de cinco fotogramas: quieto, golpe normal, golpe
fuerte, poder y golpeado. Los objetos también miran a la derecha.
Desde la raíz del repositorio::

    python -m games.robots.assets.generate_assets
"""

from __future__ import annotations

from pathlib import Path

import pygame

HERE = Path(__file__).resolve().parent
OUTLINE = (14, 12, 22)
METAL_L, METAL, METAL_D = (196, 202, 216), (136, 142, 158), (78, 82, 98)
FRAMES = 5  # quieto, golpe, golpe fuerte, poder, golpeado

# Cada robot: tres tonos de pintura (luz, base, sombra) y el color del ojo.
ROBOTS = {
    "tuerca": ((255, 170, 80), (232, 118, 36), (150, 66, 22), (255, 236, 120)),
    "voltio": ((130, 210, 255), (50, 140, 230), (26, 72, 140), (150, 255, 250)),
    "yunque": ((150, 214, 110), (86, 160, 64), (44, 94, 40), (255, 120, 80)),
    "helice": ((230, 150, 245), (176, 84, 206), (98, 40, 128), (255, 255, 255)),
}


def box(image, color, rect, radius=0):
    pygame.draw.rect(image, color, rect, border_radius=radius)


def shaded(image, paint, rect, radius=2):
    """Bloque con sombra abajo a la izquierda y luz arriba a la derecha."""
    light, base, shadow = paint
    x, y, w, h = rect
    box(image, shadow, rect, radius)
    box(image, base, (x + 1, y, w - 1, h - 2), radius)
    box(image, light, (x + w - 3, y + 1, 2, max(1, h // 2 - 1)))
    box(image, light, (x + 2, y, w - 4, 1))


def outline(image) -> pygame.Surface:
    """Añade el contorno: cada píxel vacío que toca uno lleno se pinta oscuro."""
    result = image.copy()
    width, height = image.get_size()
    for x in range(width):
        for y in range(height):
            if image.get_at((x, y)).a:
                continue
            if any(0 <= x + dx < width and 0 <= y + dy < height and image.get_at((x + dx, y + dy)).a
                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                result.set_at((x, y), OUTLINE)
    return result


def eye(image, color, x, y, frame, width=4):
    if frame == 4:  # golpeado: ojo en cruz
        for i in range(3):
            image.set_at((x + i, y - 1 + i), color)
            image.set_at((x + 2 - i, y - 1 + i), color)
        return
    box(image, OUTLINE, (x - 1, y - 1, width + 2, 4))
    box(image, color, (x, y, width, 2))


def arm(image, paint, frame, shoulder_y, reach_x=22):
    """Brazo de metal: recogido, estirado, puño grande, en alto o suelto."""
    if frame == 1:
        box(image, METAL, (reach_x, shoulder_y, 6, 3))
        box(image, METAL_L, (reach_x, shoulder_y, 6, 1))
        box(image, METAL_D, (reach_x + 6, shoulder_y - 1, 3, 5))
    elif frame == 2:
        box(image, METAL, (reach_x, shoulder_y, 4, 3))
        shaded(image, paint, (reach_x + 3, shoulder_y - 4, 5, 11), 2)
        box(image, METAL_D, (reach_x + 7, shoulder_y - 2, 2, 2))
        box(image, METAL_D, (reach_x + 7, shoulder_y + 3, 2, 2))
    elif frame == 3:
        box(image, METAL, (reach_x - 1, shoulder_y - 8, 3, 9))
        box(image, METAL_D, (reach_x - 2, shoulder_y - 11, 5, 3))
    elif frame == 4:
        box(image, METAL, (reach_x - 1, shoulder_y - 5, 3, 6))
    else:
        box(image, METAL, (reach_x - 1, shoulder_y, 3, 7))
        box(image, METAL_D, (reach_x - 2, shoulder_y + 6, 5, 3))


def tuerca(paint, eye_color, frame):
    """Equilibrado: cuerpo de caja, cabeza redonda con visor y orugas."""
    image = pygame.Surface((32, 32), pygame.SRCALPHA)
    lean = 2 if frame == 3 else 0
    box(image, METAL_D, (8, 26, 16, 5), 2)
    for x in (10, 15, 20):
        box(image, METAL_L, (x, 28, 2, 2))
    shaded(image, paint, (8 + lean, 14, 16, 12), 2)
    box(image, METAL, (11 + lean, 18, 6, 4))
    box(image, METAL_L, (11 + lean, 18, 6, 1))
    shaded(image, paint, (10 + lean, 5, 12, 9), 3)
    eye(image, eye_color, 16 + lean, 8, frame)
    box(image, METAL, (12 + lean, 2, 1, 3))
    image.set_at((12 + lean, 1), eye_color)
    if frame == 3:  # embestida: llamas detrás
        for i, color in enumerate(((255, 230, 120), (255, 150, 40), (220, 70, 20))):
            box(image, color, (2 + 2 * i, 15 + i, 6 - 2 * i, 8 - 2 * i), 2)
        arm(image, paint, 1, 17, 22)
    else:
        arm(image, paint, frame, 17)
    return image


def voltio(paint, eye_color, frame):
    """Rápido: cuerpo estrecho, bobina con chispa en la cabeza y piernas finas."""
    image = pygame.Surface((32, 32), pygame.SRCALPHA)
    step = 1 if frame in (1, 2) else 0
    for x, dx in ((11, -step), (18, step)):
        box(image, METAL, (x + dx, 22, 2, 8))
        box(image, METAL_D, (x + dx - 1, 29, 5, 2))
    shaded(image, paint, (10, 12, 12, 11), 3)
    box(image, eye_color, (13, 16, 2, 4))
    shaded(image, paint, (11, 5, 10, 8), 2)
    eye(image, eye_color, 16, 8, frame, 3)
    box(image, METAL_D, (15, 1, 2, 4))
    for y in (1, 3):
        box(image, METAL_L, (14, y, 4, 1))
    spark = (255, 255, 255) if frame == 3 else eye_color
    box(image, spark, (15, 0, 2, 1))
    if frame == 3:  # descarga: chispas alrededor
        for x, y in ((3, 8), (27, 10), (5, 22), (28, 20), (24, 3), (6, 2)):
            box(image, eye_color, (x, y, 2, 2))
            image.set_at((x + 1, y - 1), (255, 255, 255))
        arm(image, paint, 3, 15)
        box(image, METAL, (9, 7, 3, 9))
    else:
        arm(image, paint, frame, 15)
    return image


def yunque(paint, eye_color, frame):
    """Pesado: ancho, bajo, mandíbula grande y pies enormes."""
    image = pygame.Surface((32, 32), pygame.SRCALPHA)
    box(image, METAL_D, (4, 27, 10, 4), 1)
    box(image, METAL_D, (17, 27, 10, 4), 1)
    box(image, METAL, (8, 24, 4, 3))
    box(image, METAL, (20, 24, 4, 3))
    shaded(image, paint, (4, 11, 22, 14), 3)
    box(image, METAL, (7, 19, 16, 4))
    for x in range(8, 23, 3):
        box(image, METAL_D, (x, 19, 1, 4))  # rejilla de la mandíbula
    shaded(image, paint, (10, 4, 12, 8), 2)
    eye(image, eye_color, 15, 7, frame, 5)
    if frame == 3:  # pisotón: los dos puños arriba
        for x in (3, 24):
            box(image, METAL, (x, 2, 3, 10))
            box(image, METAL_D, (x - 1, 0, 5, 4))
    else:
        arm(image, paint, frame, 14, 22)
    return image


def helice(paint, eye_color, frame):
    """Ligero: cuerpo de huevo que flota con una hélice y un propulsor."""
    image = pygame.Surface((32, 32), pygame.SRCALPHA)
    flame = ((255, 240, 160), (255, 160, 60))
    box(image, flame[1], (13, 26, 6, 3), 1)
    box(image, flame[0], (14, 29 if frame != 3 else 30, 4, 2 if frame != 3 else 1))
    box(image, METAL_D, (12, 23, 8, 3))
    shaded(image, paint, (9, 8, 14, 16), 6)
    box(image, METAL_L, (12, 12, 8, 1))
    eye(image, eye_color, 15, 13, frame, 4)
    box(image, METAL, (15, 4, 2, 4))
    if frame == 3:  # aspas girando: un disco borroso y ancho
        box(image, METAL_L, (3, 2, 26, 2), 1)
        box(image, METAL, (6, 4, 20, 1))
    else:
        box(image, METAL_L, (8, 3, 16, 2), 1)
    arm(image, paint, frame, 15, 22)
    return image


DRAW = {"tuerca": tuerca, "voltio": voltio, "yunque": yunque, "helice": helice}


def strip(kind) -> pygame.Surface:
    light, base, shadow, eye_color = ROBOTS[kind]
    image = pygame.Surface((32 * FRAMES, 32), pygame.SRCALPHA)
    for frame in range(FRAMES):
        image.blit(outline(DRAW[kind]((light, base, shadow), eye_color, frame)), (32 * frame, 0))
    return image


def sword() -> pygame.Surface:
    """Espada de 24×8: empuñadura, guarda y hoja de energía."""
    image = pygame.Surface((24, 8), pygame.SRCALPHA)
    box(image, METAL_D, (0, 3, 5, 3))
    box(image, METAL, (5, 1, 2, 7))
    box(image, (120, 230, 255), (7, 2, 16, 4), 2)
    box(image, (230, 250, 255), (8, 3, 14, 1))
    return outline(image)


def laser() -> pygame.Surface:
    """Pistola láser de 14×9 con la boca verde."""
    image = pygame.Surface((14, 9), pygame.SRCALPHA)
    box(image, METAL_D, (1, 4, 4, 4))
    box(image, METAL, (0, 1, 11, 5), 1)
    box(image, METAL_L, (1, 1, 9, 1))
    box(image, (110, 255, 120), (11, 2, 3, 3))
    return outline(image)


def bomb() -> pygame.Surface:
    """Bomba redonda de 12×12 con mecha."""
    image = pygame.Surface((12, 12), pygame.SRCALPHA)
    pygame.draw.circle(image, (52, 52, 64), (6, 7), 5)
    pygame.draw.circle(image, (120, 120, 138), (4, 5), 1)
    pygame.draw.line(image, (200, 170, 110), (7, 2), (9, 0), 1)
    image.set_at((10, 0), (255, 200, 60))
    return outline(image)


def main() -> None:
    images = {f"robot_{kind}.png": strip(kind) for kind in ROBOTS}
    images.update({"sword.png": sword(), "laser.png": laser(), "bomb.png": bomb()})
    for name, image in images.items():
        destination = HERE / name
        pygame.image.save(image, str(destination))
        print(f"Escrito {destination}")


if __name__ == "__main__":
    main()
