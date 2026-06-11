import math

import pytest

from geometry import Ellipse2D, Point2D


def test_area():
    e = Ellipse2D(Point2D(0, 0), 4, 2)
    assert e.area() == pytest.approx(math.pi * 4 * 2)


def test_contains_point():
    e = Ellipse2D(Point2D(0, 0), 4, 2)
    assert e.contains_point(Point2D(0, 0)) is True
    assert e.contains_point(Point2D(10, 10)) is False


def test_get_bounding_box():
    e = Ellipse2D(Point2D(1, 1), 4, 2)
    assert e.get_bounding_box() == pytest.approx((-3.0, -1.0, 8.0, 4.0))


def test_radii_normalized_to_float():
    e = Ellipse2D(Point2D(0, 0), 4, 2)
    assert isinstance(e.horizontal_radius, float)
    assert isinstance(e.vertical_radius, float)
