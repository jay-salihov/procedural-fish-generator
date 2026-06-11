
import pytest

from geometry import Path2D, Line2D, Point2D, BezierCurve, to_json, from_json


def quad_curve(start, end, control):
    return BezierCurve(Line2D(Point2D(start), Point2D(end)), [Point2D(control)])


def closed_triangle_path():
    return Path2D([
        Line2D(Point2D(0, 0), Point2D(4, 0)),
        Line2D(Point2D(4, 0), Point2D(0, 3)),
        Line2D(Point2D(0, 3), Point2D(0, 0)),
    ], closed=True)


def test_mixed_segments_and_point_dedup():
    path = Path2D([
        Line2D(Point2D(0, 0), Point2D(2, 0)),
        quad_curve((2, 0), (4, 0), (3, 1)),
    ])
    points = path.get_points(steps_per_segment=10)
    # 2 line points + 11 curve points - 1 shared joint
    assert len(points) == 12
    assert points[0].coordinates() == (0, 0)
    assert points[-1].coordinates() == (4, 0)


def test_discontinuous_segments_raise():
    with pytest.raises(ValueError):
        Path2D([
            Line2D(Point2D(0, 0), Point2D(1, 0)),
            Line2D(Point2D(5, 5), Point2D(6, 5)),
        ])


def test_open_path_marked_closed_raises():
    with pytest.raises(ValueError):
        Path2D([Line2D(Point2D(0, 0), Point2D(1, 0))], closed=True)


def test_closed_path_points_do_not_repeat_start():
    points = closed_triangle_path().get_points()
    assert len(points) == 3
    assert points[0].coordinates() == (0, 0)


def test_closed_path_lines_include_closing_edge():
    lines = closed_triangle_path().get_lines()
    assert len(lines) == 3
    assert lines[-1].point2.coordinates() == lines[0].point1.coordinates()


def test_length_of_triangle():
    assert closed_triangle_path().length() == pytest.approx(12.0)


def test_intersections_with_line():
    path = closed_triangle_path()
    probe = Line2D(Point2D(1, -1), Point2D(1, 4))
    hits = path.intersections_with_line(probe)
    assert len(hits) == 2
    ys = sorted(p.y for p in hits)
    assert ys[0] == pytest.approx(0.0)
    assert ys[1] == pytest.approx(2.25)  # hypotenuse y = 3 - 3x/4 at x=1


def test_immutability_via_segment_copies():
    line = Line2D(Point2D(0, 0), Point2D(1, 0))
    path = Path2D([line])
    line.point1.x = 99
    assert path.segments[0].point1.x == 0


def test_serialization_round_trip():
    path = Path2D([
        Line2D(Point2D(0, 0), Point2D(2, 0)),
        quad_curve((2, 0), (0, 0), (1, 2)),
    ], closed=True)
    restored = from_json(to_json(path))
    assert isinstance(restored, Path2D)
    assert restored.closed is True
    assert len(restored.segments) == 2
    original_points = [c for p in path.get_points() for c in p.coordinates()]
    restored_points = [c for p in restored.get_points() for c in p.coordinates()]
    assert original_points == pytest.approx(restored_points)
