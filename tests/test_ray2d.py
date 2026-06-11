import pytest

from geometry import Ray2D, Point2D, Vector2D


@pytest.fixture
def x_ray():
    return Ray2D(Point2D(0, 0), Vector2D((1, 0)))


def test_point_on_ray(x_ray):
    assert x_ray.intersection_with_point(Point2D(5, 0)) is True


def test_point_off_ray_but_ahead_is_false(x_ray):
    # Regression: old code returned True for any point "ahead of" the origin,
    # ignoring perpendicular distance.
    assert x_ray.intersection_with_point(Point2D(5, 3)) is False


def test_point_behind_origin_is_false(x_ray):
    assert x_ray.intersection_with_point(Point2D(-5, 0)) is False


def test_diagonal_ray():
    ray = Ray2D(Point2D(0, 0), Vector2D((1, 1)))
    assert ray.intersection_with_point(Point2D(3, 3)) is True
    assert ray.intersection_with_point(Point2D(3, 4)) is False


def test_point_at(x_ray):
    assert x_ray.point_at(5).coordinates() == pytest.approx((5.0, 0.0))


def test_intersection_with_point_type_error(x_ray):
    with pytest.raises(TypeError):
        x_ray.intersection_with_point((1, 2))
