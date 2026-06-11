
import math

import pytest

from geometry import Point2D


def test_constructor_three_forms_equivalent():
    assert Point2D((3, 4)).coordinates() == (3, 4)
    assert Point2D(3, 4).coordinates() == (3, 4)
    assert Point2D(x=3, y=4).coordinates() == (3, 4)


def test_coordinates_is_instance_method():
    # Regression: coordinates() used to be wrongly decorated @classmethod.
    p = Point2D(1, 2)
    assert p.coordinates() == (1, 2)


def test_distance_to():
    assert Point2D(0, 0).distance_to(Point2D(3, 4)) == pytest.approx(5.0)


def test_distance_to_type_error():
    with pytest.raises(TypeError):
        Point2D(0, 0).distance_to((1, 2))


def test_offset_and_reflect_return_new_points():
    p = Point2D(1, 1)
    assert p.offset(2, 3).coordinates() == (3, 4)
    assert p.reflect_around_x_axis(0).coordinates() == (1, -1)
    assert p.coordinates() == (1, 1)  # original unchanged


def test_bad_constructor_raises():
    with pytest.raises(TypeError):
        Point2D("nope")


def test_rotate_around_origin_quarter_turn():
    p = Point2D(1, 0).rotate_around(Point2D(0, 0), math.pi / 2)
    assert p.x == pytest.approx(0.0, abs=1e-12)
    assert p.y == pytest.approx(1.0)


def test_rotate_around_arbitrary_center_half_turn():
    p = Point2D(3, 2).rotate_around(Point2D(1, 2), math.pi)
    assert p.x == pytest.approx(-1.0)
    assert p.y == pytest.approx(2.0)


def test_rotate_around_identity_and_immutability():
    original = Point2D(5, 7)
    rotated = original.rotate_around(Point2D(2, 2), 0)
    assert rotated.coordinates() == pytest.approx((5, 7))
    assert original.coordinates() == (5, 7)


def test_rotate_around_type_errors():
    with pytest.raises(TypeError):
        Point2D(1, 1).rotate_around((0, 0), 1.0)
    with pytest.raises(TypeError):
        Point2D(1, 1).rotate_around(Point2D(0, 0), "angle")
