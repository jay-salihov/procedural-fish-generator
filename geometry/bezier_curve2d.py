from typing import List, Union, Tuple
from numbers import Real
import math
from .point2d import Point2D
from .vector2d import Vector2D
from .line2d import Line2D

class BezierCurve:
    """
    A class representing a Bezier curve in 2D space defined by a line (start and end points) and control points.

    Attributes:
        start (Point2D): The starting point of the curve.
        end (Point2D): The ending point of the curve.
        control_points (List[Point2D]): A list of control points that define the shape of the curve.

    Methods:
        __repr__: Returns a string representation of the BezierCurve instance.
        copy: Returns a new instance of BezierCurve with the same attributes.
        get_points: Calculates and returns points along the Bezier curve.
        get_lines: Calculates and returns line segments approximating the Bezier curve.
        intersections_with_line: Finds intersections between the curve and a given line.
    """
    def __init__(self, line: Line2D, control_points: List[Point2D]) -> None:
        """
        Initializes a new BezierCurve instance with the given line and control points.

        Args:
            line (Line2D): A Line2D object, providing the start and end points of the curve.
            control_points (List[Point2D]): A list of control points (at least one) to shape the curve.

        Raises:
            TypeError: If line is not an instance of Line2D or control_points is not a list of Point2D instances.
            ValueError: If control_points is empty.
        """
        if not isinstance(line, Line2D):
            raise TypeError("line must be an instance of Line2D")
        if not isinstance(control_points, list) or len(control_points) < 1:
            raise ValueError("control_points must be a non-empty list")
        for point in control_points:
            if not isinstance(point, Point2D):
                raise TypeError("All control points must be instances of Point2D")

        # Copy points so later external mutation of the source line/points
        # cannot bleed into this curve (consistent with the immutable design).
        self.start = line.point1.copy()
        self.end = line.point2.copy()
        self.control_points = [point.copy() for point in control_points]

    def __repr__(self) -> str:
        """
        Returns a string representation of the BezierCurve instance.

        Returns:
            str: A string representation of the BezierCurve.
        """
        control_points_str = ", ".join([str(point) for point in self.control_points])
        return f"BezierCurve(start={self.start}, end={self.end}, control_points=[{control_points_str}])"

    def copy(self) -> "BezierCurve":
        """
        Creates and returns a new BezierCurve instance with the same attributes.

        Returns:
            BezierCurve: A new BezierCurve object with the same start, end, and control points.
        """
        # Create copies of all points
        start_copy = self.start.copy()
        end_copy = self.end.copy()
        control_points_copy = [point.copy() for point in self.control_points]

        # Create a temporary line to construct the new BezierCurve
        temp_line = Line2D(start_copy, end_copy)

        return BezierCurve(temp_line, control_points_copy)

    def get_points(self, steps: int = 100) -> List[Point2D]:
        """
        Calculates points along the Bezier curve.

        Args:
            steps (int, optional): Number of points to calculate on the curve. Defaults to 100.

        Returns:
            List[Point2D]: A list of Point2D objects representing points on the curve.

        Raises:
            ValueError: If steps is less than 2.
        """
        if not isinstance(steps, int):
            raise TypeError("steps must be an integer")
        if steps < 2:
            raise ValueError("steps must be at least 2")

        # Collect all points (start, control points, and end)
        points = [self.start] + self.control_points + [self.end]
        n = len(points) - 1
        curve_points = []

        # Calculate the position on the Bezier curve for each step
        for t in range(steps + 1):
            t_float = t / steps

            # Bernstein polynomial form of the Bezier curve
            x = sum(math.comb(n, i) * (1 - t_float)**(n - i) * t_float**i * points[i].x for i in range(n + 1))
            y = sum(math.comb(n, i) * (1 - t_float)**(n - i) * t_float**i * points[i].y for i in range(n + 1))

            curve_points.append(Point2D((x, y)))

        return curve_points

    def get_lines(self, steps: int = 100) -> List[Line2D]:
        """
        Calculates line segments that approximate the Bezier curve.

        Args:
            steps (int, optional): Number of points to calculate on the curve. Defaults to 100.

        Returns:
            List[Line2D]: A list of Line2D objects representing line segments along the curve.

        Raises:
            ValueError: If steps is less than 2.
        """
        if not isinstance(steps, int):
            raise TypeError("steps must be an integer")
        if steps < 2:
            raise ValueError("steps must be at least 2")

        points = self.get_points(steps)
        lines = []

        # Create line segments between consecutive points
        for i in range(len(points) - 1):
            lines.append(Line2D(points[i], points[i + 1]))

        return lines

    def intersections_with_line(self, line: Line2D) -> List[Point2D]:
        """
        Finds intersections between the Bezier curve and a given line.

        Args:
            line (Line2D): A Line2D object to check for intersections with this Bezier curve.

        Returns:
            List[Point2D]: A list of Point2D objects where intersections occur.

        Raises:
            TypeError: If line is not an instance of Line2D.
        """
        if not isinstance(line, Line2D):
            raise TypeError("line must be an instance of Line2D")

        intersections = []
        curve_lines = self.get_lines()

        # Check each line segment of the curve for intersection with the given line
        for curve_line in curve_lines:
            intersection = curve_line.intersection(line)
            if intersection is not None:
                # Check if this intersection point is already in our list (within a small tolerance)
                is_duplicate = False
                for existing in intersections:
                    dx = existing.x - intersection.x
                    dy = existing.y - intersection.y
                    if math.sqrt(dx**2 + dy**2) < 1e-9:
                        is_duplicate = True
                        break

                if not is_duplicate:
                    intersections.append(intersection)

        return intersections

    def _all_points(self) -> List[Point2D]:
        """Returns [start] + control_points + [end] — the full control polygon."""
        return [self.start] + self.control_points + [self.end]

    def point_at(self, t: Union[int, float]) -> Point2D:
        """
        Evaluates the Bezier curve at a single parameter value.

        Args:
            t (Union[int, float]): Curve parameter in [0, 1].

        Returns:
            Point2D: The point on the curve at parameter t.

        Raises:
            TypeError: If t is not a number.
            ValueError: If t is outside [0, 1].
        """
        if not isinstance(t, Real):
            raise TypeError("t must be a number (int or float)")
        if t < 0 or t > 1:
            raise ValueError("t must be in the range [0, 1]")

        points = self._all_points()
        n = len(points) - 1
        x = sum(math.comb(n, i) * (1 - t)**(n - i) * t**i * points[i].x for i in range(n + 1))
        y = sum(math.comb(n, i) * (1 - t)**(n - i) * t**i * points[i].y for i in range(n + 1))
        return Point2D((x, y))

    def arc_length(self, steps: int = 100) -> float:
        """
        Approximates the arc length of the curve by summing segment lengths.

        Args:
            steps (int, optional): Number of segments used for the approximation. Defaults to 100.

        Returns:
            float: The approximate arc length.

        Raises:
            ValueError: If steps is less than 2.
        """
        return sum(segment.length() for segment in self.get_lines(steps))

    def tangent_at(self, t: Union[int, float]) -> Vector2D:
        """
        Returns the tangent (derivative) vector of the curve at parameter t.

        The derivative of a degree-n Bezier curve is a degree-(n-1) Bezier curve
        whose control points are ``n * (P_{i+1} - P_i)``.

        Args:
            t (Union[int, float]): Curve parameter in [0, 1].

        Returns:
            Vector2D: The (non-normalized) tangent vector at t.

        Raises:
            TypeError: If t is not a number.
            ValueError: If t is outside [0, 1].
        """
        if not isinstance(t, Real):
            raise TypeError("t must be a number (int or float)")
        if t < 0 or t > 1:
            raise ValueError("t must be in the range [0, 1]")

        points = self._all_points()
        n = len(points) - 1  # n >= 2 (start + >=1 control + end)
        # Control points of the derivative (Hodograph) curve, degree m = n - 1.
        derivative = [(n * (points[i + 1].x - points[i].x),
                       n * (points[i + 1].y - points[i].y)) for i in range(n)]
        m = n - 1
        dx = sum(math.comb(m, i) * (1 - t)**(m - i) * t**i * derivative[i][0] for i in range(m + 1))
        dy = sum(math.comb(m, i) * (1 - t)**(m - i) * t**i * derivative[i][1] for i in range(m + 1))
        return Vector2D((dx, dy))

    def normal_at(self, t: Union[int, float]) -> Vector2D:
        """
        Returns the unit normal vector of the curve at parameter t.

        This is the unit tangent rotated 90 degrees counterclockwise.

        Args:
            t (Union[int, float]): Curve parameter in [0, 1].

        Returns:
            Vector2D: The unit normal vector at t.

        Raises:
            ValueError: If the tangent at t is a zero vector (cannot be normalized).
        """
        return self.tangent_at(t).normalize().perpendicular()

    def split(self, t: Union[int, float]) -> Tuple["BezierCurve", "BezierCurve"]:
        """
        Splits the curve at parameter t into two sub-curves using De Casteljau.

        Args:
            t (Union[int, float]): Split parameter in [0, 1].

        Returns:
            Tuple[BezierCurve, BezierCurve]: The (left, right) sub-curves, each
            of the same degree as the original.

        Raises:
            TypeError: If t is not a number.
            ValueError: If t is outside [0, 1].
        """
        if not isinstance(t, Real):
            raise TypeError("t must be a number (int or float)")
        if t < 0 or t > 1:
            raise ValueError("t must be in the range [0, 1]")

        # De Casteljau: at each level, take pairwise interpolations. The first
        # element of every level traces the left sub-curve's control polygon;
        # the last element traces the right sub-curve's (in reverse).
        level = [(p.x, p.y) for p in self._all_points()]
        left = [level[0]]
        right = [level[-1]]
        while len(level) > 1:
            level = [((1 - t) * level[i][0] + t * level[i + 1][0],
                      (1 - t) * level[i][1] + t * level[i + 1][1])
                     for i in range(len(level) - 1)]
            left.append(level[0])
            right.append(level[-1])
        right.reverse()

        left_pts = [Point2D(p) for p in left]
        right_pts = [Point2D(p) for p in right]
        left_curve = BezierCurve(Line2D(left_pts[0], left_pts[-1]), left_pts[1:-1])
        right_curve = BezierCurve(Line2D(right_pts[0], right_pts[-1]), right_pts[1:-1])
        return left_curve, right_curve

    def to_dict(self) -> dict:
        """Returns a JSON-serializable dict representation of this curve."""
        return {
            "type": "BezierCurve",
            "start": self.start.to_dict(),
            "end": self.end.to_dict(),
            "control_points": [cp.to_dict() for cp in self.control_points],
        }

    @classmethod
    def from_dict(cls, data: dict) -> "BezierCurve":
        """Reconstructs a BezierCurve from a dict produced by `to_dict`."""
        line = Line2D(Point2D.from_dict(data["start"]), Point2D.from_dict(data["end"]))
        return cls(line, [Point2D.from_dict(cp) for cp in data["control_points"]])
