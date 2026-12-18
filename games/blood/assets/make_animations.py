"""Convierte tiras de animación dibujadas a mano o generadas en fotogramas del juego.

Pon cada tira en ``assets/anim_src`` con este nombre:

    <figura>_<acción>_<dirección>_<fotogramas>.png
    hunter_walk_up_6.png    villager_dead_right_4.png    hunter_sword_attack_right_4.png

- figura: ``hunter`` (vale para las dos armas), ``hunter_sword``,
  ``hunter_crossbow`` o una criatura (``villager``, ``monk``, ``flayed``…).
- acción: ``idle``, ``walk``, ``attack``, ``shoot``, ``hurt``, ``dodge``, ``dead``,
  ``windup`` (una criatura se prepara para golpear) o ``dash`` (embestida).
- dirección: ``down``, ``downright``, ``right``, ``upright`` o ``up``; la
  izquierda es la derecha volteada.
- fotogramas: cuántos hay, en una fila de celdas iguales.

El fondo puede ser transparente o magenta plano (#FF00FF). Cada fotograma se
limpia como las demás figuras (sin semitransparencias, con borde oscuro),
se reduce a la altura de la figura del juego y se coloca con los pies en el
mismo punto, para que no tiemble. El resultado va a ``assets/anim``, con su
versión blanca para el destello, y el juego lo usa sin tocar el código.

    python games/blood/assets/make_animations.py
"""

import sys
from pathlib import Path

import pygame

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from make_sprites import crisp, flash, outline  # noqa: E402

SOURCE = HERE / "anim_src"
OUT = HERE / "anim"
ACTIONS = {"idle", "walk", "attack", "shoot", "hurt", "dodge", "dead", "windup", "dash"}
DIRECTIONS = {"down", "downright", "right", "upright", "up"}


def parse(stem):
    """``hunter_walk_up_6`` → ("hunter", "walk", "up", 6), o ValueError con el motivo."""
    parts = stem.rsplit("_", 3)
    if len(parts) != 4 or not parts[3].isdigit() or int(parts[3]) < 1:
        raise ValueError(f"{stem}: el nombre debe acabar en _<acción>_<dirección>_<fotogramas>")
    figure, action, direction, count = parts
    if action not in ACTIONS:
        raise ValueError(f"{stem}: acción {action!r}; usa {', '.join(sorted(ACTIONS))}")
    if direction not in DIRECTIONS:
        raise ValueError(f"{stem}: dirección {direction!r}; usa {', '.join(sorted(DIRECTIONS))}")
    return figure, action, direction, int(count)


def unmagenta(surface):
    """Si la lámina no trae transparencia, el magenta del fondo pasa a transparente."""
    if surface.get_bounding_rect().size != surface.get_size():
        return surface  # ya tiene zonas transparentes
    for y in range(surface.get_height()):
        for x in range(surface.get_width()):
            r, g, b, _ = surface.get_at((x, y))
            if r > 180 and b > 180 and g < 90:
                surface.set_at((x, y), (0, 0, 0, 0))
    return surface


def target_height(figure):
    """La altura de la figura del juego (sin el borde), para que encaje con las demás."""
    base = HERE / f"{'hunter_sword' if figure == 'hunter' else figure}.png"
    return pygame.image.load(base).get_height() - 2 if base.exists() else 30


def build(path):
    figure, action, direction, count = parse(path.stem)
    sheet = unmagenta(pygame.image.load(path).convert_alpha())
    cell = sheet.get_width() // count
    pieces = [sheet.subsurface((i * cell, 0, cell, sheet.get_height())) for i in range(count)]
    tallest = max(piece.get_bounding_rect(min_alpha=160).height for piece in pieces)
    scale = target_height(figure) / max(1, tallest)  # misma escala para todos: no cambian de tamaño
    frames = [outline(crisp(piece.subsurface(piece.get_bounding_rect(min_alpha=160)), scale)) for piece in pieces]
    width = max(f.get_width() for f in frames)
    height = max(f.get_height() for f in frames)
    strip = pygame.Surface((width * count, height), pygame.SRCALPHA)
    for i, frame in enumerate(frames):  # centrado y con los pies abajo
        strip.blit(frame, (i * width + (width - frame.get_width()) // 2, height - frame.get_height()))
    OUT.mkdir(exist_ok=True)
    name = f"{figure}_{action}_{direction}_{count}"
    pygame.image.save(strip, OUT / f"{name}.png")
    pygame.image.save(flash(strip), OUT / f"{name}_flash.png")
    return name, width, height


def main():
    pygame.init()
    pygame.display.set_mode((1, 1), pygame.HIDDEN)
    sources = sorted(SOURCE.glob("*.png")) if SOURCE.is_dir() else []
    if not sources:
        print(f"No hay tiras en {SOURCE}.")
    for path in sources:
        try:
            name, width, height = build(path)
        except ValueError as error:
            print(f"Saltada: {error}")
            continue
        print(f"{name}: fotogramas de {width}×{height}")


if __name__ == "__main__":
    main()
