"""JSON (de)serialization helpers for geometry primitives.

Keeps the `json` dependency and the type registry out of the primitive modules.
Every primitive provides `to_dict()` / `from_dict(cls, data)`; this module adds:

- `from_dict(data)`  — a type-dispatching reconstructor (reads the "type" key).
- `to_json(obj)`     — serialize a primitive to a JSON string.
- `from_json(s)`     — reconstruct a primitive from a JSON string.

Example:
    >>> from geometry import Rectangle2D, Point2D, to_json, from_json
    >>> s = to_json(Rectangle2D(Point2D(0, 0), 4, 2))
    >>> r = from_json(s)          # -> Rectangle2D
"""

import json

from .point2d import Point2D
from .vector2d import Vector2D
from .line2d import Line2D
from .ray2d import Ray2D
from .ellipse2d import Ellipse2D
from .circle2d import Circle2D
from .polygon2d import Polygon2D
from .rectangle2d import Rectangle2D
from .bezier_curve2d import BezierCurve
from .path2d import Path2D

# Maps the "type" tag emitted by each to_dict() back to its class.
_REGISTRY = {
    cls.__name__: cls
    for cls in (
        Point2D, Vector2D, Line2D, Ray2D, Ellipse2D,
        Circle2D, Polygon2D, Rectangle2D, BezierCurve, Path2D,
    )
}


def from_dict(data: dict):
    """Reconstructs a geometry primitive from a dict produced by its `to_dict`.

    Dispatches on the ``"type"`` field, so the concrete class does not need to
    be known in advance.

    Args:
        data (dict): A dict with a ``"type"`` key naming a known primitive.

    Returns:
        The reconstructed geometry primitive.

    Raises:
        ValueError: If ``data`` is not a dict with a recognized ``"type"``.
    """
    if not isinstance(data, dict) or "type" not in data:
        raise ValueError("serialized geometry must be a dict with a 'type' key")

    type_name = data["type"]
    if type_name not in _REGISTRY:
        raise ValueError(f"unknown geometry type: {type_name!r}")

    return _REGISTRY[type_name].from_dict(data)


def to_json(obj, **json_kwargs) -> str:
    """Serializes a geometry primitive to a JSON string.

    Args:
        obj: Any geometry primitive exposing `to_dict()`.
        **json_kwargs: Forwarded to `json.dumps` (e.g. ``indent=2``).

    Returns:
        str: The JSON representation.
    """
    return json.dumps(obj.to_dict(), **json_kwargs)


def from_json(s: str):
    """Reconstructs a geometry primitive from a JSON string (inverse of `to_json`)."""
    return from_dict(json.loads(s))
