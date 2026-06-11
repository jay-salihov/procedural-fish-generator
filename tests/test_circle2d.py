import math

import pytest

from geometry import Circle2D, Point2D


def test_radius_normalized_to_float():
    # Regression: radius used to be stored unconverted (could stay an int).
    assert isinstance(Circle2D(Point2D(0, 0), 3).radius, float)


def test_circumference_and_diameter():
    c = Circle2D(Point2D(0, 0), 5)
    assert c.circumference() == pytest.approx(2 * math.pi * 5)
    assert c.diameter() == pytest.approx(10.0)


def test_distance_to_point():
    c = Circle2D(Point2D(0, 0), 5)
    assert c.distance_to_point(Point2D(8, 0)) == pytest.approx(3.0)  # outside
    assert c.distance_to_point(Point2D(1, 0)) == pytest.approx(0.0)  # inside


def test_scale_and_translate_stay_circle():
    c = Circle2D(Point2D(0, 0), 5)
    assert isinstance(c.scale(2), Circle2D)
    assert c.scale(2).radius == pytest.approx(10.0)
    assert isinstance(c.translate(1, 1), Circle2D)
