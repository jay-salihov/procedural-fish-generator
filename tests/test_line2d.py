import pytest

from geometry import Line2D, Point2D, BezierCurve


def test_midpoint_and_length():
    line = Line2D(Point2D(0, 0), Point2D(4, 0))
    assert line.midpoint().coordinates() == (2, 0)
    assert line.length() == pytest.approx(4.0)


def test_intersection():
    a = Line2D(Point2D(0, 0), Point2D(4, 4))
    b = Line2D(Point2D(0, 4), Point2D(4, 0))
    pt = a.intersection(b)
    assert pt is not None
    assert pt.coordinates() == pytest.approx((2.0, 2.0))


def test_infinite_line_vs_segment_distance():
    seg = Line2D(Point2D(0, 0), Point2D(10, 0))
    # Point beyond the segment end: infinite-line distance is 0, segment distance is 5.
    far = Point2D(15, 0)
    assert seg.distance_to_point(far) == pytest.approx(0.0)
    assert seg.segment_distance_to_point(far) == pytest.approx(5.0)


def test_closest_point_clamps_to_segment():
    seg = Line2D(Point2D(0, 0), Point2D(10, 0))
    assert seg.closest_point_to(Point2D(5, 5)).coordinates() == pytest.approx((5.0, 0.0))
    assert seg.closest_point_to(Point2D(-3, 2)).coordinates() == pytest.approx((0.0, 0.0))
    assert seg.closest_point_to(Point2D(99, 1)).coordinates() == pytest.approx((10.0, 0.0))


def test_curve_bezier_returns_bezier():
    curve = Line2D(Point2D(0, 0), Point2D(10, 0)).curveBezier([Point2D(5, 5)])
    assert isinstance(curve, BezierCurve)
