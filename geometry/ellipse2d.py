from typing import Tuple
from numbers import Real
import math
from .point2d import Point2D

class Ellipse2D:
    """
    A class representing an ellipse in 2D space.

    Attributes:
        center (Point2D): The center point of the ellipse.
        horizontal_radius (float): The horizontal radius (semi-major axis) of the ellipse.
        vertical_radius (float): The vertical radius (semi-minor axis) of the ellipse.

    Methods:
        __repr__: Returns a string representation of the Ellipse2D instance.
        copy: Returns a new instance of Ellipse2D with the same attributes.
        area: Calculates the area of the ellipse.
        circumference: Calculates the approximate circumference of the ellipse.
        contains_point: Checks if a point is inside the ellipse.
        resize: Creates a new ellipse with modified radii.
    """
    def __init__(self, center: Point2D, horizontal_radius: float, vertical_radius: float) -> None:
        """
        Initializes a new Ellipse2D instance.

        Args:
            center (Point2D): The center point of the ellipse.
            horizontal_radius (float): The horizontal radius of the ellipse.
            vertical_radius (float): The vertical radius of the ellipse.

        Raises:
            TypeError: If center is not a Point2D instance.
            TypeError: If horizontal_radius or vertical_radius are not numbers.
            ValueError: If horizontal_radius or vertical_radius are not positive.
        """
        if not isinstance(center, Point2D):
            raise TypeError("center must be an instance of Point2D")

        if not isinstance(horizontal_radius, Real) or not isinstance(vertical_radius, Real):
            raise TypeError("radii must be numbers (int or float)")

        if horizontal_radius <= 0 or vertical_radius <= 0:
            raise ValueError("Both radii must be positive values")

        self.center = center
        self.horizontal_radius = float(horizontal_radius)
        self.vertical_radius = float(vertical_radius)

    def __repr__(self) -> str:
        """
        Returns a string representation of the Ellipse2D instance.

        Returns:
            str: A string in the format "Ellipse2D(center=Point2D(x=..., y=...), h_radius=..., v_radius=...)"
        """
        return f"Ellipse2D(center={self.center}, h_radius={self.horizontal_radius}, v_radius={self.vertical_radius})"

    def copy(self) -> "Ellipse2D":
        """
        Creates and returns a new Ellipse2D instance with the same attributes.

        Returns:
            Ellipse2D: A new Ellipse2D object with the same center and radii.
        """
        return Ellipse2D(self.center.copy(), self.horizontal_radius, self.vertical_radius)

    def area(self) -> float:
        """
        Calculates the area of the ellipse.

        Returns:
            float: The area of the ellipse.
        """
        return math.pi * self.horizontal_radius * self.vertical_radius

    def circumference(self) -> float:
        """
        Calculates the approximate circumference of the ellipse using Ramanujan's formula.

        Returns:
            float: The approximate circumference of the ellipse.
        """
        h = ((self.horizontal_radius - self.vertical_radius) ** 2) / ((self.horizontal_radius + self.vertical_radius) ** 2)
        circumference = math.pi * (self.horizontal_radius + self.vertical_radius) * (1 + (3 * h) / (10 + math.sqrt(4 - 3 * h)))
        return circumference

    def contains_point(self, point: Point2D) -> bool:
        """
        Checks if a point is inside the ellipse.

        Args:
            point (Point2D): The point to check.

        Returns:
            bool: True if the point is inside the ellipse, False otherwise.

        Raises:
            TypeError: If point is not a Point2D instance.
        """
        if not isinstance(point, Point2D):
            raise TypeError("point must be an instance of Point2D")

        dx = point.x - self.center.x
        dy = point.y - self.center.y

        return (dx ** 2) / (self.horizontal_radius ** 2) + (dy ** 2) / (self.vertical_radius ** 2) <= 1

    def resize(self, new_horizontal_radius: float, new_vertical_radius: float) -> "Ellipse2D":
        """
        Creates a new ellipse with modified radii.

        Args:
            new_horizontal_radius (float): The new horizontal radius.
            new_vertical_radius (float): The new vertical radius.

        Returns:
            Ellipse2D: A new Ellipse2D with the same center but new radii.

        Raises:
            TypeError: If either radius is not a number.
            ValueError: If either radius is not positive.
        """
        if not isinstance(new_horizontal_radius, Real) or not isinstance(new_vertical_radius, Real):
            raise TypeError("radii must be numbers (int or float)")

        if new_horizontal_radius <= 0 or new_vertical_radius <= 0:
            raise ValueError("New radii must be positive values")

        return Ellipse2D(self.center.copy(), new_horizontal_radius, new_vertical_radius)

    def translate(self, offset_x: float, offset_y: float) -> "Ellipse2D":
        """
        Creates a new ellipse with the center translated by the given offsets.

        Args:
            offset_x (float): The amount to translate in the x direction.
            offset_y (float): The amount to translate in the y direction.

        Returns:
            Ellipse2D: A new Ellipse2D with the translated center and same radii.

        Raises:
            TypeError: If either offset is not a number.
        """
        if not isinstance(offset_x, Real) or not isinstance(offset_y, Real):
            raise TypeError("offsets must be numbers (int or float)")

        new_center = self.center.offset(offset_x, offset_y)
        return Ellipse2D(new_center, self.horizontal_radius, self.vertical_radius)

    def scale(self, factor: float) -> "Ellipse2D":
        """
        Creates a new ellipse scaled by the given factor.

        Args:
            factor (float): The scaling factor to apply to both radii.

        Returns:
            Ellipse2D: A new Ellipse2D with the same center but scaled radii.

        Raises:
            TypeError: If factor is not a number.
            ValueError: If factor is not positive.
        """
        if not isinstance(factor, Real):
            raise TypeError("factor must be a number (int or float)")

        if factor <= 0:
            raise ValueError("Scaling factor must be positive")

        return Ellipse2D(
            self.center.copy(),
            self.horizontal_radius * factor,
            self.vertical_radius * factor
        )

    def get_bounding_box(self) -> Tuple[float, float, float, float]:
        """
        Gets the bounding box of the ellipse.

        Returns:
            Tuple[float, float, float, float]: A tuple of (left, top, width, height)
        """
        left = self.center.x - self.horizontal_radius
        top = self.center.y - self.vertical_radius
        width = self.horizontal_radius * 2
        height = self.vertical_radius * 2
        return (left, top, width, height)

    def to_dict(self) -> dict:
        """Returns a JSON-serializable dict representation of this ellipse."""
        return {
            "type": "Ellipse2D",
            "center": self.center.to_dict(),
            "horizontal_radius": self.horizontal_radius,
            "vertical_radius": self.vertical_radius,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Ellipse2D":
        """Reconstructs an Ellipse2D from a dict produced by `to_dict`."""
        return cls(Point2D.from_dict(data["center"]),
                   data["horizontal_radius"], data["vertical_radius"])
