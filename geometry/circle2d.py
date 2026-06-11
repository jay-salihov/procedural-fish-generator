from numbers import Real
import math
from .point2d import Point2D
from .ellipse2d import Ellipse2D

class Circle2D(Ellipse2D):
    """
    A class representing a circle in 2D space, which is a special case of an ellipse.

    Attributes:
        center (Point2D): The center point of the circle.
        radius (float): The radius of the circle.

    Methods:
        __repr__: Returns a string representation of the Circle2D instance.
        copy: Returns a new instance of Circle2D with the same attributes.
        resize: Creates a new circle with a modified radius.
        diameter: Returns the diameter of the circle.
        circumference: Returns the circumference of the circle (exact calculation).
    """
    def __init__(self, center: Point2D, radius: float) -> None:
        """
        Initializes a new Circle2D instance.

        Args:
            center (Point2D): The center point of the circle.
            radius (float): The radius of the circle.

        Raises:
            TypeError: If center is not a Point2D instance.
            TypeError: If radius is not a number.
            ValueError: If radius is not positive.
        """
        super().__init__(center, radius, radius)  # A circle is an ellipse with equal radii
        self.radius = float(radius)  # Store the radius as a convenience property (normalized to float, like Ellipse2D's radii)

    def __repr__(self) -> str:
        """
        Returns a string representation of the Circle2D instance.

        Returns:
            str: A string in the format "Circle2D(center=Point2D(x=..., y=...), radius=...)"
        """
        return f"Circle2D(center={self.center}, radius={self.radius})"

    def copy(self) -> "Circle2D":
        """
        Creates and returns a new Circle2D instance with the same attributes.

        Returns:
            Circle2D: A new Circle2D object with the same center and radius.
        """
        return Circle2D(self.center.copy(), self.radius)

    def resize(self, new_radius: float) -> "Circle2D":
        """
        Creates a new circle with a modified radius.

        Args:
            new_radius (float): The new radius.

        Returns:
            Circle2D: A new Circle2D with the same center but new radius.

        Raises:
            TypeError: If new_radius is not a number.
            ValueError: If new_radius is not positive.
        """
        if not isinstance(new_radius, Real):
            raise TypeError("radius must be a number (int or float)")

        if new_radius <= 0:
            raise ValueError("New radius must be a positive value")

        return Circle2D(self.center.copy(), new_radius)

    def diameter(self) -> float:
        """
        Returns the diameter of the circle.

        Returns:
            float: The diameter of the circle.
        """
        return self.radius * 2

    def circumference(self) -> float:
        """
        Returns the exact circumference of the circle.

        Returns:
            float: The circumference of the circle.
        """
        return 2 * math.pi * self.radius

    def scale(self, factor: float) -> "Circle2D":
        """
        Creates a new circle scaled by the given factor.

        Args:
            factor (float): The scaling factor to apply to the radius.

        Returns:
            Circle2D: A new Circle2D with the same center but scaled radius.

        Raises:
            TypeError: If factor is not a number.
            ValueError: If factor is not positive.
        """
        if not isinstance(factor, Real):
            raise TypeError("factor must be a number (int or float)")

        if factor <= 0:
            raise ValueError("Scaling factor must be positive")

        return Circle2D(self.center.copy(), self.radius * factor)

    def translate(self, offset_x: float, offset_y: float) -> "Circle2D":
        """
        Creates a new circle with the center translated by the given offsets.

        Args:
            offset_x (float): The amount to translate in the x direction.
            offset_y (float): The amount to translate in the y direction.

        Returns:
            Circle2D: A new Circle2D with the translated center and same radius.

        Raises:
            TypeError: If either offset is not a number.
        """
        if not isinstance(offset_x, Real) or not isinstance(offset_y, Real):
            raise TypeError("offsets must be numbers (int or float)")

        new_center = self.center.offset(offset_x, offset_y)
        return Circle2D(new_center, self.radius)

    def distance_to_point(self, point: Point2D) -> float:
        """
        Distance from a point to the circle.

        Returns 0.0 if the point is inside or on the circle; otherwise the
        distance from the point to the nearest point on the circle's boundary.

        Args:
            point (Point2D): The query point.

        Returns:
            float: The distance to the circle (0.0 if inside or on it).

        Raises:
            TypeError: If point is not a Point2D instance.
        """
        if not isinstance(point, Point2D):
            raise TypeError("point must be an instance of Point2D")

        return max(0.0, self.center.distance_to(point) - self.radius)

    def to_dict(self) -> dict:
        """Returns a JSON-serializable dict representation of this circle."""
        return {"type": "Circle2D", "center": self.center.to_dict(), "radius": self.radius}

    @classmethod
    def from_dict(cls, data: dict) -> "Circle2D":
        """Reconstructs a Circle2D from a dict produced by `to_dict`."""
        return cls(Point2D.from_dict(data["center"]), data["radius"])
