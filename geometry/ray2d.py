from typing import Union
from numbers import Real
from .point2d import Point2D
from .vector2d import Vector2D

class Ray2D:
    """
    A class representing a 2D ray.

    Attributes:
        origin (Point2D): The origin point of the ray.
        direction (Vector2D): The direction vector of the ray.

    Methods:
        __repr__: Returns a string representation of the Ray2D instance.
        copy: Returns a new instance of Ray2D with the same origin and direction.
        translate: Translates the ray by a given offset.
        scale: Scales the direction vector by a given scalar.
        point_at: Returns the point at a specified distance along the ray.
        intersection_with_point: Checks if the ray intersects with a given point.
        intersection_with_ray: Checks if the ray intersects with another ray.
    """
    def __init__(self, origin: Point2D, direction: Vector2D) -> None:
        """
        Initializes a new Ray2D instance with the given origin and direction.

        Args:
            origin (Point2D): The origin point of the ray.
            direction (Vector2D): The direction vector of the ray.

        Raises:
            TypeError: If origin is not an instance of Point2D or direction is not an instance of Vector2D.
        """
        if not isinstance(origin, Point2D):
            raise TypeError("Origin must be an instance of Point2D")
        if not isinstance(direction, Vector2D):
            raise TypeError("Direction must be an instance of Vector2D")

        self.origin = origin
        self.direction = direction

    def __repr__(self) -> str:
        """
        Returns a string representation of the Ray2D instance.

        Returns:
            str: A string in the format "Ray2D(origin=Point2D(x=..., y=...), direction=Vector2D(x=..., y=...))"
        """
        return f"Ray2D(origin={self.origin}, direction={self.direction})"

    def copy(self) -> "Ray2D":
        """
        Creates and returns a new Ray2D instance with the same origin and direction.

        Returns:
            Ray2D: A new Ray2D object with the same origin and direction.
        """
        return Ray2D(self.origin.copy(), self.direction.copy())

    def translate(self, offset_x: Union[int, float], offset_y: Union[int, float]) -> "Ray2D":
        """
        Translates the ray by the given offset in both the x and y directions.

        Args:
            offset_x (Union[int, float]): The value to offset the x-coordinate of the origin.
            offset_y (Union[int, float]): The value to offset the y-coordinate of the origin.

        Returns:
            Ray2D: A new Ray2D instance with the translated origin.

        Raises:
            TypeError: If either offset_x or offset_y is not a float or an integer.
        """
        if not isinstance(offset_x, Real) or not isinstance(offset_y, Real):
            raise TypeError("Offset values must be of type float or int")

        new_origin = self.origin.offset(offset_x, offset_y)
        return Ray2D(new_origin, self.direction)

    def scale(self, scalar: Union[int, float]) -> "Ray2D":
        """
        Scales the direction of the ray by a given scalar.

        Args:
            scalar (Union[int, float]): The scalar by which to scale the direction vector.

        Returns:
            Ray2D: A new Ray2D instance with the scaled direction.

        Raises:
            TypeError: If the scalar is not a number (int or float).
        """
        if not isinstance(scalar, Real):
            raise TypeError("Scalar must be a number (int or float)")

        new_direction = self.direction.scale(scalar)
        return Ray2D(self.origin, new_direction)

    def point_at(self, t: Union[int, float]) -> Point2D:
        """
        Returns the point at a specified distance along the ray.

        Args:
            t (Union[int, float]): The scalar distance from the origin along the ray.

        Returns:
            Point2D: A new Point2D instance representing the point at distance t along the ray.

        Raises:
            TypeError: If t is not a number (int or float).
        """
        if not isinstance(t, Real):
            raise TypeError("t must be a number (int or float)")

        scaled_direction = self.direction.scale(t)
        return self.origin.copy().offset(scaled_direction.x, scaled_direction.y)

    def intersection_with_point(self, point: Point2D, tol: float = 1e-9) -> bool:
        """
        Checks if a given point lies on the ray.

        A point lies on the ray when it is the projection of the ray for some
        parameter ``t >= 0`` AND it actually sits on the ray's line (zero
        perpendicular distance). Checking only ``t >= 0`` is insufficient: that
        accepts any point "ahead of" the origin, even far off the ray.

        Args:
            point (Point2D): The point to test.
            tol (float, optional): Numerical tolerance. Defaults to 1e-9.

        Returns:
            bool: True if the point lies on the ray, False otherwise.

        Raises:
            TypeError: If point is not a Point2D instance.
        """
        if not isinstance(point, Point2D):
            raise TypeError("point must be an instance of Point2D")

        # Ray equation: origin + t * direction
        direction_to_point = Vector2D((point.x - self.origin.x, point.y - self.origin.y))
        dir_len_sq = self.direction.dot(self.direction)
        if dir_len_sq == 0:
            # Degenerate (zero-length) direction: the ray is just its origin.
            return abs(direction_to_point.x) <= tol and abs(direction_to_point.y) <= tol

        t = self.direction.dot(direction_to_point) / dir_len_sq
        if t < -tol:
            return False  # Point is behind the origin.

        # Require the point to actually lie on the ray's line.
        projected = self.point_at(t)
        return abs(projected.x - point.x) <= tol and abs(projected.y - point.y) <= tol

    def intersection_with_ray(self, other: "Ray2D") -> Union[Point2D, None]:
        """
        Checks if the ray intersects with another ray.

        Args:
            other (Ray2D): The other ray to check for intersection.

        Returns:
            Point2D or None: The intersection point if the rays intersect, None otherwise.
        """
        # Solve the system of equations for intersection point
        denom = self.direction.x * other.direction.y - self.direction.y * other.direction.x
        if denom == 0:
            return None  # Parallel rays, no intersection

        # Using Cramer's rule to find the intersection point
        dx = other.origin.x - self.origin.x
        dy = other.origin.y - self.origin.y
        t1 = (dx * other.direction.y - dy * other.direction.x) / denom

        # If t1 >= 0, intersection occurs in the direction of the ray
        if t1 >= 0:
            return self.point_at(t1)

        return None

    def to_dict(self) -> dict:
        """Returns a JSON-serializable dict representation of this ray."""
        return {"type": "Ray2D", "origin": self.origin.to_dict(), "direction": self.direction.to_dict()}

    @classmethod
    def from_dict(cls, data: dict) -> "Ray2D":
        """Reconstructs a Ray2D from a dict produced by `to_dict`."""
        return cls(Point2D.from_dict(data["origin"]), Vector2D.from_dict(data["direction"]))
