"""Headless smoke test for the geometry/rendering decoupling.

Run with:  python smoke_test.py     (uses the SDL dummy video driver, no window)

Covers:
  1. The geometry package imports cleanly (catches relative-import / ray2d regressions).
  2. The blocking-bug fixes hold (Point2D.coordinates() instance method, ray2d
     no longer self-imports or instantiates at module load).
  3. The app-side renderer can draw every primitive type onto a surface.
"""

import os
import sys

# Must be set before pygame initialises a video backend.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

REPO_ROOT = os.path.dirname(os.path.abspath(__file__))
# renderer.py and colors.py live in fish_app/ and use bare imports.
sys.path.insert(0, os.path.join(REPO_ROOT, "fish_app"))

# Imports must follow the SDL env var + sys.path setup above.
import pygame  # noqa: E402
from geometry import (  # noqa: E402
    Point2D, Vector2D, Line2D, Ray2D, Ellipse2D, Circle2D,
    Polygon2D, Rectangle2D, BezierCurve, Path2D,
)
import renderer  # noqa: E402
from colors import CANVAS_BG  # noqa: E402
from fish_params import FishParams, CAUDAL_TYPES  # noqa: E402
from presets import PRESETS  # noqa: E402
from fish_model import build_fish, layout_fish  # noqa: E402


def test_package_imports_and_bugfixes():
    # coordinates() was wrongly a @classmethod; now a normal instance method.
    assert Point2D(3, 4).coordinates() == (3, 4)
    # All three constructor forms resolve to the same point.
    assert Point2D((1, 2)).coordinates() == (1, 2)
    assert Point2D(x=5, y=6).coordinates() == (5, 6)
    # ray2d.py: relative imports work and there is no stray module-level instance.
    ray = Ray2D(Point2D(0, 0), Vector2D((1, 0)))
    assert ray.point_at(5).coordinates() == (5, 0)
    # Line2D.curveBezier convenience returns a real BezierCurve.
    curve = Line2D(Point2D(0, 0), Point2D(10, 0)).curveBezier([Point2D(5, 5)])
    assert isinstance(curve, BezierCurve)
    assert len(curve.get_points(10)) > 0


def test_renderer_covers_every_primitive():
    pygame.init()
    surface = pygame.Surface((800, 600))
    objs = [
        Point2D(10, 10),
        Line2D(Point2D(0, 0), Point2D(50, 50)),
        Ray2D(Point2D(0, 0), Vector2D((1, 1))),
        Ellipse2D(Point2D(100, 100), 40, 20),
        Circle2D(Point2D(200, 200), 30),
        Polygon2D([Point2D(0, 0), Point2D(10, 0), Point2D(5, 10)]),
        Rectangle2D(Point2D(0, 0), 60, 40),
        Line2D(Point2D(0, 0), Point2D(100, 0)).curveBezier([Point2D(50, 50)]),
        Path2D([Line2D(Point2D(0, 0), Point2D(40, 0)),
                Line2D(Point2D(40, 0), Point2D(20, 30)),
                Line2D(Point2D(20, 30), Point2D(0, 0))], closed=True),
    ]
    for obj in objs:
        renderer.draw(surface, obj)
    # Filled closed path with a distinct rim.
    renderer.draw(surface, objs[-1], color=(200, 0, 0), width=0,
                  outline_color=(0, 0, 0))
    pygame.quit()


def _render_fish(params):
    surface = pygame.Surface((790, 700))
    surface.fill(CANVAS_BG)
    origin, scale = layout_fish(params, (0, 0, 790, 700))
    fish = build_fish(params, origin, scale)
    for obj, kwargs in fish.render_list:
        renderer.draw(surface, obj, **kwargs)
    return surface


def _fish_pixel_count(surface):
    """Number of pixels that differ from the canvas background."""
    background_pixels = pygame.transform.threshold(
        None, surface, CANVAS_BG, set_behavior=0)
    return surface.get_width() * surface.get_height() - background_pixels


def test_every_preset_and_caudal_type_renders():
    pygame.init()
    preset_counts = {}
    for name, preset in PRESETS.items():
        params = FishParams()
        params.apply(preset)
        count = _fish_pixel_count(_render_fish(params))
        assert count > 5000, f"preset {name} rendered almost nothing ({count}px)"
        preset_counts[name] = count
    # Distinct presets must produce visibly different images.
    assert len(set(preset_counts.values())) == len(preset_counts)

    for caudal_type in CAUDAL_TYPES:
        params = FishParams()
        params.caudal_type = caudal_type
        count = _fish_pixel_count(_render_fish(params))
        assert count > 5000, f"caudal {caudal_type} rendered almost nothing"
    pygame.quit()


if __name__ == "__main__":
    test_package_imports_and_bugfixes()
    test_renderer_covers_every_primitive()
    test_every_preset_and_caudal_type_renders()
    print("smoke test: all checks passed")
