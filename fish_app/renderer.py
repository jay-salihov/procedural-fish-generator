"""Rendering adapter: draws pure geometry primitives onto a pygame surface.

The geometry package is rendering-agnostic (no pygame). This module is the only
place that knows how to turn a geometry object into pixels — it reads each
primitive's data (coordinates, vertices, sampled points, bounding box) and calls
the appropriate ``pygame.draw`` function. It never mutates the objects.
"""

import pygame
from colors import BLACK, GREEN
from geometry import (
    Point2D,
    Line2D,
    Ray2D,
    Circle2D,
    Ellipse2D,
    Rectangle2D,
    Polygon2D,
    BezierCurve,
    Path2D,
)


def _int_xy(point):
    return (int(point.x), int(point.y))


def draw(surface, obj, color=BLACK, width=1, *, point_radius=4,
         ray_length=100, steps=100, draw_control_points=False,
         outline_color=None, outline_width=1):
    """Draw a geometry object onto ``surface``.

    Args:
        surface: A pygame surface to draw on.
        obj: A geometry primitive (Point2D, Line2D, Ray2D, Ellipse2D, Circle2D,
            Polygon2D, Rectangle2D, BezierCurve, or Path2D).
        color: Outline/fill color.
        width: Stroke width (0 fills, for shapes that support it).
        point_radius: Radius used when rendering a Point2D.
        ray_length: Length to extend a Ray2D for drawing.
        steps: Sample count for a BezierCurve polyline, or per-segment sample
            count for a Path2D.
        draw_control_points: If True, also mark a BezierCurve's control points.
        outline_color: For a filled Path2D (width=0), an optional rim color
            drawn as antialiased lines over the fill edge.
        outline_width: Stroke width of the Path2D rim (1 = antialiased).

    Raises:
        TypeError: If ``obj`` is not a supported geometry primitive.
    """
    # Subclasses must be checked before their bases (Circle2D before Ellipse2D,
    # Rectangle2D before Polygon2D).
    if isinstance(obj, Point2D):
        pygame.draw.circle(surface, color, _int_xy(obj), point_radius)

    elif isinstance(obj, Line2D):
        pygame.draw.line(surface, color, _int_xy(obj.point1), _int_xy(obj.point2), width)

    elif isinstance(obj, Ray2D):
        end = obj.point_at(ray_length)
        pygame.draw.line(surface, color, _int_xy(obj.origin), _int_xy(end), width)

    elif isinstance(obj, (Circle2D, Ellipse2D)):
        left, top, w, h = obj.get_bounding_box()
        pygame.draw.ellipse(surface, color, (int(left), int(top), int(w), int(h)), width)

    elif isinstance(obj, (Rectangle2D, Polygon2D)):
        pygame.draw.polygon(surface, color, [_int_xy(v) for v in obj.vertices], width)

    elif isinstance(obj, BezierCurve):
        points = [_int_xy(p) for p in obj.get_points(steps)]
        if len(points) >= 2:
            pygame.draw.lines(surface, color, False, points, width)
        if draw_control_points:
            for cp in obj.control_points:
                pygame.draw.circle(surface, GREEN, _int_xy(cp), point_radius)

    elif isinstance(obj, Path2D):
        points = [_int_xy(p) for p in obj.get_points(steps)]
        if len(points) < 2:
            return
        if obj.closed and width == 0:
            pygame.draw.polygon(surface, color, points, 0)
            rim = outline_color if outline_color is not None else color
            if outline_width <= 1:
                pygame.draw.aalines(surface, rim, True, points)
            else:
                pygame.draw.lines(surface, rim, True, points, outline_width)
        else:
            pygame.draw.lines(surface, color, obj.closed, points, max(width, 1))

    else:
        raise TypeError(f"renderer.draw: unsupported geometry object {type(obj).__name__}")
