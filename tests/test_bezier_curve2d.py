import pytest

from geometry import BezierCurve, Line2D, Point2D, Vector2D


def quad_curve():
    # Symmetric quadratic: endpoints (0,0)-(10,0), control (5,10).
    return Line2D(Point2D(0, 0), Point2D(10, 0)).curveBezier([Point2D(5, 10)])


def test_get_points_hits_endpoints():
    pts = quad_curve().get_points(10)
    assert pts[0].coordinates() == pytest.approx((0.0, 0.0))
    assert pts[-1].coordinates() == pytest.approx((10.0, 0.0))


def test_point_at():
    # Apex of a symmetric quadratic at t=0.5 is (5, 5).
    assert quad_curve().point_at(0.5).coordinates() == pytest.approx((5.0, 5.0))


def test_point_at_out_of_range_raises():
    with pytest.raises(ValueError):
        quad_curve().point_at(1.5)


def test_arc_length_exceeds_chord():
    curve = quad_curve()
    assert curve.arc_length() > 10.0  # longer than the straight chord


def test_tangent_and_normal():
    curve = quad_curve()
    tan = curve.tangent_at(0.5)
    assert isinstance(tan, Vector2D)
    assert tan.y == pytest.approx(0.0)  # horizontal at the apex
    normal = curve.normal_at(0.5)
    assert normal.magnitude() == pytest.approx(1.0)  # unit normal


def test_split_continuity_and_degree():
    curve = quad_curve()
    left, right = curve.split(0.5)
    # Halves meet at the split point.
    assert left.end.coordinates() == pytest.approx(right.start.coordinates())
    assert left.end.coordinates() == pytest.approx((5.0, 5.0))
    # Same degree as the original (one control point each for a quadratic).
    assert len(left.control_points) == 1
    assert len(right.control_points) == 1


def test_control_points_copied_at_construction():
    # Regression: mutating a source control point must not leak into the curve.
    cp = Point2D(5, 10)
    curve = BezierCurve(Line2D(Point2D(0, 0), Point2D(10, 0)), [cp])
    cp.y = 999
    assert curve.control_points[0].y == 10
