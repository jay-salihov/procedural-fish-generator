"""Renders every preset and every caudal fin type to PNG files for visual
review, without opening a window (SDL dummy driver).

Run from inside fish_app/:
    SDL_VIDEODRIVER=dummy ../.venv/bin/python dump_previews.py [output_dir]
"""

import os
import sys

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

import renderer
from colors import CANVAS_BG
from fish_params import FishParams, CAUDAL_TYPES
from presets import PRESETS
from fish_model import build_fish, layout_fish

SIZE = (790, 700)


def render_fish(params: FishParams) -> pygame.Surface:
    surface = pygame.Surface(SIZE)
    surface.fill(CANVAS_BG)
    origin, scale = layout_fish(params, (0, 0, SIZE[0], SIZE[1]))
    fish = build_fish(params, origin, scale)
    for obj, kwargs in fish.render_list:
        renderer.draw(surface, obj, **kwargs)
    return surface


def main(out_dir: str = "previews") -> None:
    pygame.init()
    pygame.display.set_mode((1, 1))
    os.makedirs(out_dir, exist_ok=True)

    for name, preset in PRESETS.items():
        params = FishParams()
        params.apply(preset)
        path = os.path.join(out_dir, f"preset_{name.lower()}.png")
        pygame.image.save(render_fish(params), path)
        print(f"wrote {path}")

    for caudal_type in CAUDAL_TYPES:
        params = FishParams()
        params.caudal_type = caudal_type
        path = os.path.join(out_dir, f"caudal_{caudal_type}.png")
        pygame.image.save(render_fish(params), path)
        print(f"wrote {path}")

    pygame.quit()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "previews")
