import math

import pytest

from geometry import Rectangle2D, Polygon2D, Point2D


def rect():
    return Rectangle2D(Point2D(0, 0), 4, 2)


def test_scale_returns_rectangle_with_working_width():
    # Regression: inherited Polygon2D.scale returned a Polygon2D, so .width() broke.
    scaled = rect().scale(2)
    assert isinstance(scaled, Rectangle2D)
    assert scaled.width() == pytest.approx(8.0)
    assert scaled.height() == pytest.approx(4.0)


def test_translate_returns_rectangle():
    moved = rect().translate(10, 5)
    assert isinstance(moved, Rectangle2D)
    assert moved.vertices[0].coordinates() == (10, 5)
    assert moved.width() == pytest.approx(4.0)


def test_negative_scale_still_valid_rectangle():
    scaled = rect().scale(-2)
    assert isinstance(scaled, Rectangle2D)
    assert scaled.width() == pytest.approx(8.0)
    assert scaled.height() == pytest.approx(4.0)


def test_rotate_returns_polygon():
    rotated = rect().rotate(math.pi / 4)
    assert type(rotated) is Polygon2D


def test_split_vertical():
    parts = rect().split_vertical(4)
    assert len(parts) == 4
    assert all(isinstance(p, Rectangle2D) for p in parts)
    assert all(p.width() == pytest.approx(1.0) for p in parts)
