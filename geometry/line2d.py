from typing import List, Optional, TYPE_CHECKING
from numbers import Real
import math
from .point2d import Point2D

if TYPE_CHECKING:
    # For the curveBezier() return annotation only; imported lazily at runtime
    # inside the method to avoid a circular import.
    from .bezier_curve2d import BezierCurve

class Line2D:
    """
    A class representing a line segment in 2D space defined by two endpoints.

    Attributes:
        point1 (Point2D): The first endpoint of the line.
        point2 (Point2D): The second endpoint of the line.

    Methods:
        __repr__: Returns a string representation of the Line2D instance.
        copy: Returns a new instance of Line2D with the same endpoints.
        length: Calculates the length of the line segment.
        midpoint: Calculates the midpoint of the line segment.
        slope: Calculates the slope of the line segment.
        distance_to_point: Calculates the perpendicular distance from a point to the line.
        intersection: Finds the intersection point with another line.
        mirror_around_axis: Creates a new line mirrored around specified axis.
        subdivide: Subdivides the line into n equal segments.
        offset: Creates a new line offset by the specified x and y values.
    """
    def __init__(self, point1: Point2D, point2: Optional[Point2D] = None,
                 slope: Optional[float] = None, length: Optional[float] = None) -> None:
        """
        Initializes a Line2D object with two points or one point with slope and length.

        Args:
            point1 (Point2D): The first endpoint of the line.
            point2 (Optional[Point2D]): The second endpoint of the line.
            slope (Optional[float]): The slope of the line, if point2 is not provided.
            length (Optional[float]): The length of the line, if point2 is not provided.

        Raises:
            TypeError: If point1 is not a Point2D instance.
            ValueError: If neither point2 nor both slope and length are provided.
        """
        if not isinstance(point1, Point2D):
            raise TypeError("point1 must be an instance of Point2D")

        if point2 is not None:
            # Initialization with two points
            if not isinstance(point2, Point2D):
                raise TypeError("point2 must be an instance of Point2D")

            self.point1 = point1
            self.point2 = point2

        elif slope is not None and length is not None:
            # Initialization with a starting point, slope, and length
            if not isinstance(slope, Real):
                raise TypeError("slope must be a number (int or float)")
            if not isinstance(length, Real) or length <= 0:
                raise TypeError("length must be a positive number (int or float)")

            angle = math.atan(slope)  # Calculate the angle from the slope
            dx = length * math.cos(angle)
            dy = length * math.sin(angle)

            self.point1 = point1
            self.point2 = Point2D((point1.x + dx, point1.y + dy))

        else:
            raise ValueError("Either point2 or both slope and length must be provided.")

    def __repr__(self) -> str:
        """
        Returns a string representation of the Line2D instance.

        Returns:
            str: A string in the format "Line2D(point1=Point2D(x=..., y=...), point2=Point2D(x=..., y=...))"
        """
        return f"Line2D(point1={self.point1}, point2={self.point2})"

    def copy(self) -> "Line2D":
        """
        Creates and returns a new Line2D instance with the same endpoints.

        Returns:
            Line2D: A new Line2D object with the same point1 and point2 as the original.
        """
        return Line2D(self.point1.copy(), self.point2.copy())

    def length(self) -> float:
        """
        Calculates the length of the line segment.

        Returns:
            float: The length of the line segment.
        """
        dx = self.point2.x - self.point1.x
        dy = self.point2.y - self.point1.y
        return math.sqrt(dx**2 + dy**2)

    def midpoint(self) -> Point2D:
        """
        Calculates the midpoint of the line segment.

        Returns:
            Point2D: The midpoint of the line segment.
        """
        mid_x = (self.point1.x + self.point2.x) / 2
        mid_y = (self.point1.y + self.point2.y) / 2
        return Point2D((mid_x, mid_y))

    def slope(self) -> Optional[float]:
        """
        Calculates the slope of the line segment.

        Returns:
            Optional[float]: The slope of the line segment, or None if the line is vertical.
        """
        dx = self.point2.x - self.point1.x
        if dx == 0:
            return None  # Slope is undefined (vertical line)
        dy = self.point2.y - self.point1.y
        return dy / dx

    def distance_to_point(self, point: Point2D) -> float:
        """
        Calculates the perpendicular distance from a point to the line.

        Args:
            point (Point2D): The point to calculate the distance from.

        Returns:
            float: The perpendicular distance from the point to the line.

        Raises:
            TypeError: If point is not a Point2D instance.
        """
        if not isinstance(point, Point2D):
            raise TypeError("point must be an instance of Point2D")

        x1, y1 = self.point1.x, self.point1.y
        x2, y2 = self.point2.x, self.point2.y
        x0, y0 = point.x, point.y

        numerator = abs((y2 - y1) * x0 - (x2 - x1) * y0 + x2 * y1 - y2 * x1)
        denominator = math.sqrt((y2 - y1)**2 + (x2 - x1)**2)

        return numerator / denominator if denominator != 0 else 0

    def closest_point_to(self, point: Point2D) -> Point2D:
        """
        Returns the point on this line SEGMENT closest to the given point.

        Unlike `distance_to_point` (which measures distance to the infinite
        line), this clamps the projection to the segment's endpoints.

        Args:
            point (Point2D): The query point.

        Returns:
            Point2D: The closest point on the segment.

        Raises:
            TypeError: If point is not a Point2D instance.
        """
        if not isinstance(point, Point2D):
            raise TypeError("point must be an instance of Point2D")

        dx = self.point2.x - self.point1.x
        dy = self.point2.y - self.point1.y
        len_sq = dx * dx + dy * dy
        if len_sq == 0:  # Degenerate segment (both endpoints coincide)
            return self.point1.copy()

        t = ((point.x - self.point1.x) * dx + (point.y - self.point1.y) * dy) / len_sq
        t = max(0.0, min(1.0, t))  # Clamp to the segment.
        return Point2D((self.point1.x + t * dx, self.point1.y + t * dy))

    def segment_distance_to_point(self, point: Point2D) -> float:
        """
        Distance from a point to this line SEGMENT (not the infinite line).

        Args:
            point (Point2D): The query point.

        Returns:
            float: The distance to the closest point on the segment.

        Raises:
            TypeError: If point is not a Point2D instance.
        """
        return self.closest_point_to(point).distance_to(point)

    def intersection(self, other: "Line2D", tol: float = 1e-9) -> Optional[Point2D]:
        """
        Finds the intersection point with another line.

        Args:
            other (Line2D): The other line to find intersection with.
            tol (float, optional): Tolerance for floating-point comparisons. Defaults to 1e-9.

        Returns:
            Optional[Point2D]: The intersection point if it exists within segment bounds, otherwise None.

        Raises:
            TypeError: If other is not a Line2D instance.
        """
        if not isinstance(other, Line2D):
            raise TypeError("other must be an instance of Line2D")

        x1, y1 = self.point1.x, self.point1.y
        x2, y2 = self.point2.x, self.point2.y
        x3, y3 = other.point1.x, other.point1.y
        x4, y4 = other.point2.x, other.point2.y

        # Calculate the denominator of the intersection formula
        denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)

        # If lines are parallel or coincident
        if abs(denom) < tol:
            return None

        # Calculate intersection point
        intersect_x = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / denom
        intersect_y = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / denom

        # Check if intersection point is within both line segments
        def within_bounds(a, b, c):
            return min(a, b) - tol <= c <= max(a, b) + tol

        if (within_bounds(x1, x2, intersect_x) and within_bounds(y1, y2, intersect_y) and
            within_bounds(x3, x4, intersect_x) and within_bounds(y3, y4, intersect_y)):
            return Point2D((intersect_x, intersect_y))

        return None

    def mirror_around_axis(self, x_axis: Optional[float] = None,
                           y_axis: Optional[float] = None) -> "Line2D":
        """
        Creates a new line mirrored around the specified axis or axes.

        Args:
            x_axis (Optional[float]): The y-coordinate of the x-axis to mirror around.
                                     If None, no mirroring around x-axis is applied.
            y_axis (Optional[float]): The x-coordinate of the y-axis to mirror around.
                                     If None, no mirroring around y-axis is applied.

        Returns:
            Line2D: A new Line2D object that represents the line mirrored around specified axis or axes.

        Raises:
            ValueError: If neither x_axis nor y_axis is provided.
        """
        if x_axis is None and y_axis is None:
            raise ValueError("At least one axis (x_axis or y_axis) must be provided for mirroring.")

        # Start with original points
        mirrored_point1 = self.point1.copy()
        mirrored_point2 = self.point2.copy()

        # Mirror around the x-axis if specified
        if x_axis is not None:
            if not isinstance(x_axis, Real):
                raise TypeError("x_axis must be a number (int or float)")
            mirrored_point1 = mirrored_point1.reflect_around_x_axis(x_axis)
            mirrored_point2 = mirrored_point2.reflect_around_x_axis(x_axis)

        # Mirror around the y-axis if specified
        if y_axis is not None:
            if not isinstance(y_axis, Real):
                raise TypeError("y_axis must be a number (int or float)")
            mirrored_point1 = mirrored_point1.reflect_around_y_axis(y_axis)
            mirrored_point2 = mirrored_point2.reflect_around_y_axis(y_axis)

        # Create a new Line2D object with mirrored points
        return Line2D(mirrored_point1, mirrored_point2)

    def subdivide(self, n: int) -> List["Line2D"]:
        """
        Subdivides the line into n equal segments.

        Args:
            n (int): The number of segments to divide the line into.

        Returns:
            List[Line2D]: A list of Line2D objects representing the subdivided segments.

        Raises:
            ValueError: If n is less than 1.
            TypeError: If n is not an integer.
        """
        if not isinstance(n, int):
            raise TypeError("n must be an integer")
        if n < 1:
            raise ValueError("Number of subdivisions must be at least 1.")

        segments = []
        dx = (self.point2.x - self.point1.x) / n
        dy = (self.point2.y - self.point1.y) / n

        for i in range(n):
            start_point = Point2D((self.point1.x + i * dx, self.point1.y + i * dy))
            end_point = Point2D((self.point1.x + (i + 1) * dx, self.point1.y + (i + 1) * dy))
            segments.append(Line2D(start_point, end_point))

        return segments

    def offset(self, offset_x: Optional[float] = None,
               offset_y: Optional[float] = None) -> "Line2D":
        """
        Creates a new line offset by the specified x and y values.

        Args:
            offset_x (Optional[float]): The value to offset the x-coordinates of both endpoints.
            offset_y (Optional[float]): The value to offset the y-coordinates of both endpoints.

        Returns:
            Line2D: A new Line2D object with the offset coordinates.
        """
        if offset_x is None and offset_y is None:
            return self.copy()

        new_point1 = Point2D((
            self.point1.x + (offset_x if offset_x is not None else 0),
            self.point1.y + (offset_y if offset_y is not None else 0)
        ))

        new_point2 = Point2D((
            self.point2.x + (offset_x if offset_x is not None else 0),
            self.point2.y + (offset_y if offset_y is not None else 0)
        ))

        return Line2D(new_point1, new_point2)

    def reverse_slope(self) -> "Line2D":
        """
        Creates a new line with the same starting point but opposite slope.

        Returns:
            Line2D: A new Line2D object with the same point1 but a direction opposite to the original.
        """
        current_slope = self.slope()
        if current_slope is None:  # Vertical line
            # Return a horizontal line of the same length
            return Line2D(
                self.point1,
                Point2D((self.point1.x + self.length(), self.point1.y))
            )
        else:
            # Create a new line with the negative slope
            return Line2D(
                point1=self.point1,
                slope=-current_slope,
                length=self.length()
            )

    def curveBezier(self, control_points: List["Point2D"]) -> "BezierCurve":
        """
        Builds a Bezier curve whose start and end are this line's endpoints.

        Args:
            control_points (List[Point2D]): A non-empty list of control points shaping the curve.

        Returns:
            BezierCurve: A new BezierCurve using this line and the given control points.
        """
        # Imported lazily: bezier_curve2d imports line2d, so a module-level
        # import here would be circular.
        from .bezier_curve2d import BezierCurve
        return BezierCurve(self, control_points)

    def to_dict(self) -> dict:
        """Returns a JSON-serializable dict representation of this line segment."""
        return {"type": "Line2D", "point1": self.point1.to_dict(), "point2": self.point2.to_dict()}

    @classmethod
    def from_dict(cls, data: dict) -> "Line2D":
        """Reconstructs a Line2D from a dict produced by `to_dict`."""
        return cls(Point2D.from_dict(data["point1"]), Point2D.from_dict(data["point2"]))
