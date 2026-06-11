from typing import List, Union

from .point2d import Point2D
from .line2d import Line2D
from .bezier_curve2d import BezierCurve

PathSegment = Union[Line2D, BezierCurve]


def _segment_start(segment: PathSegment) -> Point2D:
    """Returns the start point of a path segment (Line2D or BezierCurve)."""
    return segment.point1 if isinstance(segment, Line2D) else segment.start


def _segment_end(segment: PathSegment) -> Point2D:
    """Returns the end point of a path segment (Line2D or BezierCurve)."""
    return segment.point2 if isinstance(segment, Line2D) else segment.end


class Path2D:
    """
    A composite path made of consecutive Line2D and/or BezierCurve segments.

    Segments must be continuous: each segment starts where the previous one
    ends (within a small tolerance). A closed path additionally requires the
    last segment to end where the first one starts, describing the boundary
    of a filled region.

    Attributes:
        segments (List[Union[Line2D, BezierCurve]]): The ordered segments.
        closed (bool): Whether the path is a closed loop.

    Methods:
        __repr__: Returns a string representation of the Path2D instance.
        copy: Returns a new instance of Path2D with copied segments.
        get_points: Samples the whole path into a list of points.
        get_lines: Approximates the whole path as line segments.
        length: Returns the approximate total length of the path.
        intersections_with_line: Finds intersections with a given line.
    """

    CONTINUITY_TOLERANCE = 1e-6

    def __init__(self, segments: List[PathSegment], closed: bool = False) -> None:
        """
        Initializes a new Path2D instance from an ordered list of segments.

        Args:
            segments (List[Union[Line2D, BezierCurve]]): At least one segment;
                consecutive segments must share endpoints within tolerance.
            closed (bool): If True, the path must loop back to its start.

        Raises:
            TypeError: If segments is not a list of Line2D/BezierCurve objects.
            ValueError: If segments is empty or the segments are not continuous.
        """
        if not isinstance(segments, list) or len(segments) < 1:
            raise ValueError("segments must be a non-empty list")
        for segment in segments:
            if not isinstance(segment, (Line2D, BezierCurve)):
                raise TypeError("All segments must be Line2D or BezierCurve instances")
        if not isinstance(closed, bool):
            raise TypeError("closed must be a bool")

        for previous, current in zip(segments, segments[1:]):
            if _segment_end(previous).distance_to(_segment_start(current)) > self.CONTINUITY_TOLERANCE:
                raise ValueError("Path segments must be continuous (end of one = start of next)")
        if closed and _segment_end(segments[-1]).distance_to(_segment_start(segments[0])) > self.CONTINUITY_TOLERANCE:
            raise ValueError("A closed path must end where it starts")

        # Copy segments so later external mutation cannot bleed into this path
        # (consistent with the immutable design).
        self.segments = [segment.copy() for segment in segments]
        self.closed = closed

    def __repr__(self) -> str:
        """
        Returns a string representation of the Path2D instance.

        Returns:
            str: A string in the format "Path2D(segments=..., closed=...)".
        """
        return f"Path2D(segments={len(self.segments)}, closed={self.closed})"

    def copy(self) -> "Path2D":
        """
        Creates and returns a new Path2D instance with copied segments.

        Returns:
            Path2D: A new Path2D object equivalent to this one.
        """
        return Path2D([segment.copy() for segment in self.segments], self.closed)

    def get_points(self, steps_per_segment: int = 30) -> List[Point2D]:
        """
        Samples the whole path into an ordered list of points.

        Line segments contribute their two endpoints; Bezier segments are
        sampled with ``steps_per_segment`` steps. Shared joint points between
        consecutive segments are emitted only once. For a closed path the
        first point is not repeated at the end.

        Args:
            steps_per_segment (int, optional): Sample steps per Bezier
                segment. Defaults to 30.

        Returns:
            List[Point2D]: The sampled points along the path.

        Raises:
            TypeError: If steps_per_segment is not an integer.
            ValueError: If steps_per_segment is less than 2.
        """
        if not isinstance(steps_per_segment, int):
            raise TypeError("steps_per_segment must be an integer")
        if steps_per_segment < 2:
            raise ValueError("steps_per_segment must be at least 2")

        points: List[Point2D] = []
        for segment in self.segments:
            if isinstance(segment, Line2D):
                segment_points = [segment.point1.copy(), segment.point2.copy()]
            else:
                segment_points = segment.get_points(steps_per_segment)
            if points:
                segment_points = segment_points[1:]  # joint already emitted
            points.extend(segment_points)

        if self.closed and len(points) > 1 and points[0].distance_to(points[-1]) <= self.CONTINUITY_TOLERANCE:
            points.pop()

        return points

    def get_lines(self, steps_per_segment: int = 30) -> List[Line2D]:
        """
        Approximates the whole path as consecutive line segments.

        Args:
            steps_per_segment (int, optional): Sample steps per Bezier
                segment. Defaults to 30.

        Returns:
            List[Line2D]: Line segments tracing the path (closing edge
            included for a closed path).
        """
        points = self.get_points(steps_per_segment)
        lines = [Line2D(points[i], points[i + 1]) for i in range(len(points) - 1)]
        if self.closed and len(points) > 2:
            lines.append(Line2D(points[-1], points[0]))
        return lines

    def length(self, steps_per_segment: int = 30) -> float:
        """
        Returns the approximate total length of the path.

        Args:
            steps_per_segment (int, optional): Sample steps per Bezier
                segment. Defaults to 30.

        Returns:
            float: The summed length of the approximating line segments.
        """
        return sum(line.length() for line in self.get_lines(steps_per_segment))

    def intersections_with_line(self, line: Line2D, steps_per_segment: int = 30) -> List[Point2D]:
        """
        Finds intersections between the path and a given line segment.

        Args:
            line (Line2D): The line to intersect with.
            steps_per_segment (int, optional): Sample steps per Bezier
                segment. Defaults to 30.

        Returns:
            List[Point2D]: The intersection points (duplicates within
            tolerance removed).

        Raises:
            TypeError: If line is not an instance of Line2D.
        """
        if not isinstance(line, Line2D):
            raise TypeError("line must be an instance of Line2D")

        intersections: List[Point2D] = []
        for path_line in self.get_lines(steps_per_segment):
            intersection = path_line.intersection(line)
            if intersection is None:
                continue
            if all(intersection.distance_to(existing) > 1e-9 for existing in intersections):
                intersections.append(intersection)
        return intersections

    def to_dict(self) -> dict:
        """Returns a JSON-serializable dict representation of this path."""
        return {
            "type": "Path2D",
            "segments": [segment.to_dict() for segment in self.segments],
            "closed": self.closed,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Path2D":
        """Reconstructs a Path2D from a dict produced by `to_dict`."""
        segments = []
        for segment_data in data["segments"]:
            if segment_data["type"] == "Line2D":
                segments.append(Line2D.from_dict(segment_data))
            else:
                segments.append(BezierCurve.from_dict(segment_data))
        return cls(segments, data["closed"])
