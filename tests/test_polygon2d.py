import pytest

from geometry import Polygon2D, Point2D


def triangle():
    return Polygon2D([Point2D(0, 0), Point2D(4, 0), Point2D(2, 3)])


def test_area_shoelace():
    assert triangle().area() == pytest.approx(6.0)


def test_contains_point():
    poly = triangle()
    assert poly.contains_point(Point2D(2, 1)) is True
    assert poly.contains_point(Point2D(10, 10)) is False


def test_distance_to_point():
    poly = triangle()
    assert poly.distance_to_point(Point2D(2, 1)) == pytest.approx(0.0)  # inside
    assert poly.distance_to_point(Point2D(0, -3)) == pytest.approx(3.0)  # below bottom edge


def test_check_self_intersection_is_staticmethod():
    # Callable on the class without an instance.
    bowtie = [Point2D(0, 0), Point2D(2, 2), Point2D(2, 0), Point2D(0, 2)]
    assert Polygon2D.check_self_intersection(bowtie) is True
    with pytest.raises(ValueError):
        Polygon2D(bowtie)


def test_vertices_copied_at_construction():
    # Regression: mutating the source points after construction must not leak in.
    pts = [Point2D(0, 0), Point2D(4, 0), Point2D(2, 3)]
    poly = Polygon2D(pts)
    pts[0].x = 999
    assert poly.vertices[0].x == 0


def test_translate_returns_polygon():
    moved = triangle().translate(1, 1)
    assert isinstance(moved, Polygon2D)
    assert moved.vertices[0].coordinates() == (1, 1)
