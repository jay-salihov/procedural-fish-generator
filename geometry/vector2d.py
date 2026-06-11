from typing import Union, Tuple
from numbers import Real
from math import sqrt, atan2, acos

class Vector2D:
    """
    A class representing a 2D vector in Cartesian coordinates.

    Attributes:
        x (float): The x-component of the vector.
        y (float): The y-component of the vector.

    Methods:
        __repr__: Returns a string representation of the Vector2D instance.
        copy: Returns a new instance of Vector2D with the same components.
        magnitude: Returns the magnitude (length) of the vector.
        normalize: Returns a normalized version of the vector (unit vector).
        add: Adds another vector to the current vector and returns the result.
        subtract: Subtracts another vector from the current vector and returns the result.
        scale: Scales the vector by a given scalar and returns the result.
        dot: Computes the dot product of the current vector with another vector.
    """
    def __init__(self, coordinates: Tuple[float, float]) -> None:
        """
        Initializes a new Vector2D instance with the given coordinates.

        Args:
            coordinates (Tuple[float, float]): A tuple containing the x and y components of the vector.

        Raises:
            TypeError: If the coordinates are not provided as a tuple.
            ValueError: If the tuple contains fewer than two elements or more than two elements.
        """
        if not isinstance(coordinates, tuple):
            raise TypeError("Coordinates must be a tuple")
        if len(coordinates) < 2:
            raise ValueError("Coordinates must contain at least two elements (x and y)")

        try:
            self.x, self.y = coordinates
        except ValueError:
            raise ValueError("Coordinates must be a tuple of exactly two elements (x, y)")

    def __repr__(self) -> str:
        """
        Returns a string representation of the Vector2D instance.

        Returns:
            str: A string in the format "Vector2D(x=..., y=...)"
        """
        return f"Vector2D(x={self.x}, y={self.y})"

    def copy(self) -> "Vector2D":
        """
        Creates and returns a new Vector2D instance with the same components.

        Returns:
            Vector2D: A new Vector2D object with the same x and y values as the original.
        """
        return Vector2D((self.x, self.y))

    def magnitude(self) -> float:
        """
        Computes the magnitude (length) of the vector.

        Returns:
            float: The magnitude of the vector.
        """
        return sqrt(self.x**2 + self.y**2)

    def normalize(self) -> "Vector2D":
        """
        Returns a normalized (unit) vector, having a magnitude of 1.

        Returns:
            Vector2D: A new Vector2D instance representing the normalized vector.

        Raises:
            ValueError: If the vector has zero magnitude (cannot normalize a zero vector).
        """
        mag = self.magnitude()
        if mag == 0:
            raise ValueError("Cannot normalize a zero vector")
        return Vector2D((self.x / mag, self.y / mag))

    def add(self, other: "Vector2D") -> "Vector2D":
        """
        Adds another vector to this vector.

        Args:
            other (Vector2D): The vector to add.

        Returns:
            Vector2D: The resulting vector after addition.

        Raises:
            TypeError: If the other object is not an instance of Vector2D.
        """
        if not isinstance(other, Vector2D):
            raise TypeError("The argument must be an instance of Vector2D")
        return Vector2D((self.x + other.x, self.y + other.y))

    def subtract(self, other: "Vector2D") -> "Vector2D":
        """
        Subtracts another vector from this vector.

        Args:
            other (Vector2D): The vector to subtract.

        Returns:
            Vector2D: The resulting vector after subtraction.

        Raises:
            TypeError: If the other object is not an instance of Vector2D.
        """
        if not isinstance(other, Vector2D):
            raise TypeError("The argument must be an instance of Vector2D")
        return Vector2D((self.x - other.x, self.y - other.y))

    def scale(self, scalar: Union[int, float]) -> "Vector2D":
        """
        Scales the vector by a given scalar.

        Args:
            scalar (Union[int, float]): The scalar by which to scale the vector.

        Returns:
            Vector2D: A new Vector2D instance with the scaled components.

        Raises:
            TypeError: If the scalar is not a number (int or float).
        """
        if not isinstance(scalar, Real):
            raise TypeError("Scalar must be a number (int or float)")
        return Vector2D((self.x * scalar, self.y * scalar))

    def dot(self, other: "Vector2D") -> float:
        """
        Computes the dot product of this vector and another vector.

        Args:
            other (Vector2D): The other vector.

        Returns:
            float: The dot product of the two vectors.

        Raises:
            TypeError: If the other object is not an instance of Vector2D.
        """
        if not isinstance(other, Vector2D):
            raise TypeError("The argument must be an instance of Vector2D")
        return self.x * other.x + self.y * other.y

    def cross(self, other: "Vector2D") -> float:
        """
        Computes the 2D cross product (a scalar) of this vector and another.

        The 2D cross product is the z-component of the 3D cross product; its
        sign indicates orientation (positive = counterclockwise) and its
        magnitude equals the area of the parallelogram spanned by the vectors.

        Args:
            other (Vector2D): The other vector.

        Returns:
            float: The scalar cross product (self.x * other.y - self.y * other.x).

        Raises:
            TypeError: If the other object is not an instance of Vector2D.
        """
        if not isinstance(other, Vector2D):
            raise TypeError("The argument must be an instance of Vector2D")
        return self.x * other.y - self.y * other.x

    def angle(self) -> float:
        """
        Returns the angle of the vector measured from the positive x-axis.

        Returns:
            float: The angle in radians, in the range (-pi, pi].
        """
        return atan2(self.y, self.x)

    def angle_between(self, other: "Vector2D") -> float:
        """
        Computes the unsigned angle between this vector and another.

        Args:
            other (Vector2D): The other vector.

        Returns:
            float: The angle in radians, in the range [0, pi].

        Raises:
            TypeError: If the other object is not an instance of Vector2D.
            ValueError: If either vector has zero magnitude.
        """
        if not isinstance(other, Vector2D):
            raise TypeError("The argument must be an instance of Vector2D")

        mag_product = self.magnitude() * other.magnitude()
        if mag_product == 0:
            raise ValueError("Cannot compute the angle with a zero-length vector")

        # Clamp to [-1, 1] to guard against floating-point drift outside acos's domain.
        cos_theta = max(-1.0, min(1.0, self.dot(other) / mag_product))
        return acos(cos_theta)

    def perpendicular(self) -> "Vector2D":
        """
        Returns a vector perpendicular to this one (rotated 90 degrees counterclockwise).

        Returns:
            Vector2D: A new Vector2D perpendicular to this vector.
        """
        return Vector2D((-self.y, self.x))

    def project_onto(self, other: "Vector2D") -> "Vector2D":
        """
        Projects this vector onto another vector.

        Args:
            other (Vector2D): The vector to project onto.

        Returns:
            Vector2D: The vector projection of this vector onto ``other``.

        Raises:
            TypeError: If the other object is not an instance of Vector2D.
            ValueError: If ``other`` has zero magnitude.
        """
        if not isinstance(other, Vector2D):
            raise TypeError("The argument must be an instance of Vector2D")

        other_len_sq = other.dot(other)
        if other_len_sq == 0:
            raise ValueError("Cannot project onto a zero-length vector")

        return other.scale(self.dot(other) / other_len_sq)

    def to_dict(self) -> dict:
        """Returns a JSON-serializable dict representation of this vector."""
        return {"type": "Vector2D", "x": self.x, "y": self.y}

    @classmethod
    def from_dict(cls, data: dict) -> "Vector2D":
        """Reconstructs a Vector2D from a dict produced by `to_dict`."""
        return cls((data["x"], data["y"]))
