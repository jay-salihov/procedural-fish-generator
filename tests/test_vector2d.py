import math

import pytest

from geometry import Vector2D


def test_cross_product_scalar():
    assert Vector2D((1, 0)).cross(Vector2D((0, 1))) == pytest.approx(1.0)
    assert Vector2D((0, 1)).cross(Vector2D((1, 0))) == pytest.approx(-1.0)


def test_angle():
    assert Vector2D((1, 0)).angle() == pytest.approx(0.0)
    assert Vector2D((0, 1)).angle() == pytest.approx(math.pi / 2)


def test_angle_between():
    assert Vector2D((1, 0)).angle_between(Vector2D((0, 1))) == pytest.approx(math.pi / 2)
    assert Vector2D((1, 0)).angle_between(Vector2D((1, 0))) == pytest.approx(0.0)


def test_angle_between_zero_vector_raises():
    with pytest.raises(ValueError):
        Vector2D((1, 0)).angle_between(Vector2D((0, 0)))


def test_perpendicular():
    p = Vector2D((1, 0)).perpendicular()
    assert (p.x, p.y) == (0, 1)


def test_project_onto():
    proj = Vector2D((2, 3)).project_onto(Vector2D((1, 0)))
    assert (proj.x, proj.y) == pytest.approx((2.0, 0.0))


def test_project_onto_zero_vector_raises():
    with pytest.raises(ValueError):
        Vector2D((1, 1)).project_onto(Vector2D((0, 0)))


def test_normalize_zero_raises():
    with pytest.raises(ValueError):
        Vector2D((0, 0)).normalize()
