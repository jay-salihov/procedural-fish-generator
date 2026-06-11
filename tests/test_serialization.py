import pytest

from geometry import (
    Point2D, Vector2D, Line2D, Ray2D, Ellipse2D, Circle2D,
    Polygon2D, Rectangle2D, to_json, from_json, from_dict,
)


def sample_objects():
    return [
        Point2D(3, 4),
        Vector2D((1, 2)),
        Line2D(Point2D(0, 0), Point2D(5, 5)),
        Ray2D(Point2D(0, 0), Vector2D((1, 0))),
        Ellipse2D(Point2D(1, 1), 4, 2),
        Circle2D(Point2D(2, 2), 3),
        Polygon2D([Point2D(0, 0), Point2D(4, 0), Point2D(2, 3)]),
        Rectangle2D(Point2D(0, 0), 4, 2),
        Line2D(Point2D(0, 0), Point2D(10, 0)).curveBezier([Point2D(5, 5)]),
    ]


@pytest.mark.parametrize("obj", sample_objects(), ids=lambda o: type(o).__name__)
def test_json_round_trip_preserves_type_and_data(obj):
    restored = from_json(to_json(obj))
    assert type(restored) is type(obj)
    assert restored.to_dict() == obj.to_dict()


@pytest.mark.parametrize("obj", sample_objects(), ids=lambda o: type(o).__name__)
def test_from_dict_dispatch(obj):
    restored = from_dict(obj.to_dict())
    assert type(restored) is type(obj)


def test_rectangle_round_trip_stays_usable():
    r = from_json(to_json(Rectangle2D(Point2D(0, 0), 4, 2)))
    assert isinstance(r, Rectangle2D)
    assert r.width() == pytest.approx(4.0)


def test_from_dict_rejects_bad_input():
    with pytest.raises(ValueError):
        from_dict({"no_type": True})
    with pytest.raises(ValueError):
        from_dict({"type": "NotAThing"})
