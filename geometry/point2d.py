from typing import Tuple, Union
from numbers import Real
from math import hypot, sin, cos

class Point2D:
    """
    A class representing a 2D point in Cartesian coordinates.

    Attributes:
        x (float): The x-coordinate of the point.
        y (float): The y-coordinate of the point.

    Methods:
        __repr__: Returns a string representation of the Point2D instance.
        copy: Returns a new instance of Point2D with the same coordinates.
        reflect_around_x_axis: Reflects the point across a horizontal axis (default is y=0).
        reflect_around_y_axis: Reflects the point across a vertical axis (default is x=0).
        offset: Offsets the point's coordinates by the specified x and y amounts.
    """
    def __init__(self, coordinates: Union[Tuple[float, float], float] = None,
                 y: float = None, *, x: float = None) -> None:
        """
        Initializes a new Point2D instance with the given coordinates.

        Accepts three equivalent forms::

            Point2D((3, 4))     # tuple form
            Point2D(3, 4)       # two positional args
            Point2D(x=3, y=4)   # keyword args

        Args:
            coordinates: Either an ``(x, y)`` tuple, or the x-coordinate when ``y``
                is supplied positionally.
            y: The y-coordinate (for the positional or keyword forms).
            x: The x-coordinate (keyword form only).

        Raises:
            TypeError: If the resolved coordinates are not numbers, or are not a tuple.
            ValueError: If the tuple does not contain exactly two elements.
        """
        if x is not None:
            cx, cy = x, y
        elif y is not None:
            cx, cy = coordinates, y
        else:
            if not isinstance(coordinates, tuple):
                raise TypeError("Coordinates must be a tuple, or pass x and y separately")
            if len(coordinates) < 2:
                raise ValueError("Coordinates must contain at least two elements (x and y)")
            try:
                cx, cy = coordinates
            except ValueError:
                raise ValueError("Coordinates must be a tuple of exactly two elements (x, y)")

        if not isinstance(cx, Real) or not isinstance(cy, Real):
            raise TypeError("x and y coordinates must be numbers")
        self.x, self.y = cx, cy

    def __repr__(self) -> str:
        """
        Returns a string representation of the Point2D instance.

        Returns:
            str: A string in the format "Point2D(x=..., y=...)"
        """
        return f"Point2D(x={self.x}, y={self.y})"

    def coordinates(self) -> tuple:
        """
        Returns a tuple representation of the Point2D instance coordinates.

        Returns:
            tuple: A tuple with x and y coordinates (x, y)"
        """
        return (self.x, self.y)

    def copy(self) -> "Point2D":
        """
        Creates and returns a new Point2D instance with the same coordinates.

        Returns:
            Point2D: A new Point2D object with the same x and y values as the original.
        """
        return Point2D((self.x, self.y))

    def reflect_around_x_axis(self, x_axis: Union[int, float] = 0) -> "Point2D":
        """
        Reflects the point across a horizontal axis, typically the x-axis (y = 0).

        Args:
            x_axis (Union[int, float], optional): The value of the x-axis to reflect across. Defaults to 0.

        Returns:
            Point2D: A new Point2D instance with the reflected coordinates.

        Raises:
            TypeError: If x_axis is not a float or an integer.
        """
        if not isinstance(x_axis, Real):
            raise TypeError("x_axis must be float or int")

        return Point2D((self.x, 2 * x_axis - self.y))

    def reflect_around_y_axis(self, y_axis: Union[int, float] = 0) -> "Point2D":
        """
        Reflects the point across a vertical axis, typically the y-axis (x = 0).

        Args:
            y_axis (Union[int, float], optional): The value of the y-axis to reflect across. Defaults to 0.

        Returns:
            Point2D: A new Point2D instance with the reflected coordinates.

        Raises:
            TypeError: If y_axis is not a float or an integer.
        """
        if not isinstance(y_axis, Real):
            raise TypeError("y_axis must be float or int")

        return Point2D((2 * y_axis - self.x, self.y))

    def offset(self, offset_x:Union[int, float]=0, offset_y:Union[int, float]=0) -> "Point2D":
        """
        Offsets the point's coordinates by the specified x and y values.

        Args:
            offset_x (Union[int, float], optional): The value by which to offset the x-coordinate. Defaults to 0.
            offset_y (Union[int, float], optional): The value by which to offset the y-coordinate. Defaults to 0.

        Returns:
            Point2D: A new Point2D instance with the updated coordinates after the offset.

        Raises:
            TypeError: If either offset_x or offset_y is not a float or an integer.
        """
        if not isinstance(offset_x, Real) or not isinstance(offset_y, Real):
            raise TypeError("Offset values must be of type float or int")

        return Point2D((self.x+offset_x, self.y+offset_y))

    def rotate_around(self, center: "Point2D", angle: Union[int, float]) -> "Point2D":
        """
        Rotates the point around an arbitrary center by the given angle.

        Args:
            center (Point2D): The point to rotate around.
            angle (Union[int, float]): The rotation angle in radians
                (counterclockwise in a y-up frame; clockwise on screen
                coordinates where y points down).

        Returns:
            Point2D: A new Point2D instance with the rotated coordinates.

        Raises:
            TypeError: If center is not a Point2D or angle is not a number.
        """
        if not isinstance(center, Point2D):
            raise TypeError("center must be an instance of Point2D")
        if not isinstance(angle, Real):
            raise TypeError("angle must be a number (int or float)")

        dx, dy = self.x - center.x, self.y - center.y
        cos_a, sin_a = cos(angle), sin(angle)
        return Point2D((center.x + dx * cos_a - dy * sin_a,
                        center.y + dx * sin_a + dy * cos_a))

    def distance_to(self, other: "Point2D") -> float:
        """
        Computes the Euclidean distance between this point and another point.

        Args:
            other (Point2D): The other point.

        Returns:
            float: The straight-line distance between the two points.

        Raises:
            TypeError: If other is not a Point2D instance.
        """
        if not isinstance(other, Point2D):
            raise TypeError("other must be an instance of Point2D")

        return hypot(self.x - other.x, self.y - other.y)

    def to_dict(self) -> dict:
        """Returns a JSON-serializable dict representation of this point."""
        return {"type": "Point2D", "x": self.x, "y": self.y}

    @classmethod
    def from_dict(cls, data: dict) -> "Point2D":
        """Reconstructs a Point2D from a dict produced by `to_dict`."""
        return cls(data["x"], data["y"])
