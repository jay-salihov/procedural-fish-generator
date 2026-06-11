from typing import List, Optional
from numbers import Real
from .point2d import Point2D
from .line2d import Line2D
from .polygon2d import Polygon2D

class Rectangle2D(Polygon2D):
    """
    A class representing a rectangle in 2D space.

    Attributes:
        vertices (List[Point2D]): A list of Point2D objects defining the vertices of the rectangle.

    Methods:
        __init__: Initializes a Rectangle2D with a bottom-left corner, width, and height.
        __repr__: Returns a string representation of the Rectangle2D instance.
        copy: Returns a new instance of Rectangle2D with the same attributes.
        width: Returns the width of the rectangle.
        height: Returns the height of the rectangle.
        left_line: Returns the left side of the rectangle as a Line2D object.
        right_line: Returns the right side of the rectangle as a Line2D object.
        top_line: Returns the top side of the rectangle as a Line2D object.
        bottom_line: Returns the bottom side of the rectangle as a Line2D object.
        get_edges: Returns all four edges of the rectangle as Line2D objects.
        split_horizontal: Splits the rectangle horizontally into n parts.
        split_vertical: Splits the rectangle vertically into n parts.
        subdivide: Subdivides the rectangle into a grid of n×n rectangles.
        contains_rectangle: Checks if another rectangle is contained within this one.
        intersects_rectangle: Checks if this rectangle intersects with another.
        area: Calculates the area of the rectangle.
        perimeter: Calculates the perimeter of the rectangle.
    """
    def __init__(self, bottom_left: Point2D, width: float, height: float) -> None:
        """
        Initializes a new Rectangle2D instance.

        Args:
            bottom_left (Point2D): The bottom-left corner of the rectangle.
            width (float): The width of the rectangle.
            height (float): The height of the rectangle.

        Raises:
            TypeError: If bottom_left is not a Point2D instance.
            TypeError: If width or height are not numbers.
            ValueError: If width or height are not positive.
        """
        if not isinstance(bottom_left, Point2D):
            raise TypeError("bottom_left must be an instance of Point2D")
        if not isinstance(width, Real) or not isinstance(height, Real):
            raise TypeError("width and height must be numbers (int or float)")
        if width <= 0 or height <= 0:
            raise ValueError("width and height must be positive values")

        # Define the vertices of the rectangle (counterclockwise from bottom-left)
        vertices = [
            bottom_left,
            Point2D((bottom_left.x + width, bottom_left.y)),
            Point2D((bottom_left.x + width, bottom_left.y + height)),
            Point2D((bottom_left.x, bottom_left.y + height))
        ]

        # Initialize the parent Polygon2D with the vertices
        super().__init__(vertices, allow_self_intersection=False)

        # Store the width and height for convenience
        self._width = width
        self._height = height

    def __repr__(self) -> str:
        """
        Returns a string representation of the Rectangle2D instance.

        Returns:
            str: A string in the format "Rectangle2D(bottom_left=Point2D(x=..., y=...), width=..., height=...)"
        """
        return f"Rectangle2D(bottom_left={self.vertices[0]}, width={self.width()}, height={self.height()})"

    def copy(self) -> "Rectangle2D":
        """
        Creates and returns a new Rectangle2D instance with the same attributes.

        Returns:
            Rectangle2D: A new Rectangle2D object with the same bottom-left corner, width, and height.
        """
        return Rectangle2D(self.vertices[0].copy(), self.width(), self.height())

    def width(self) -> float:
        """
        Returns the width of the rectangle.

        Returns:
            float: The width of the rectangle.
        """
        return self._width

    def height(self) -> float:
        """
        Returns the height of the rectangle.

        Returns:
            float: The height of the rectangle.
        """
        return self._height

    def left_line(self) -> Line2D:
        """
        Returns the left side of the rectangle as a Line2D object.

        Returns:
            Line2D: The left side of the rectangle.
        """
        return Line2D(self.vertices[0], self.vertices[3])

    def right_line(self) -> Line2D:
        """
        Returns the right side of the rectangle as a Line2D object.

        Returns:
            Line2D: The right side of the rectangle.
        """
        return Line2D(self.vertices[1], self.vertices[2])

    def top_line(self) -> Line2D:
        """
        Returns the top side of the rectangle as a Line2D object.

        Returns:
            Line2D: The top side of the rectangle.
        """
        return Line2D(self.vertices[3], self.vertices[2])

    def bottom_line(self) -> Line2D:
        """
        Returns the bottom side of the rectangle as a Line2D object.

        Returns:
            Line2D: The bottom side of the rectangle.
        """
        return Line2D(self.vertices[0], self.vertices[1])

    def get_edges(self) -> List[Line2D]:
        """
        Returns the edges of the rectangle as a list of Line2D objects, ordered clockwise from the bottom-left.

        Returns:
            List[Line2D]: The four edges of the rectangle.
        """
        return [
            self.bottom_line(),
            self.right_line(),
            self.top_line(),
            self.left_line()
        ]

    def split_horizontal(self, n: int) -> List["Rectangle2D"]:
        """
        Splits the rectangle horizontally into n parts and returns an array of new rectangles.

        Args:
            n (int): Number of parts to split the rectangle into horizontally.

        Returns:
            List[Rectangle2D]: A list of n Rectangle2D objects representing the horizontal splits.

        Raises:
            TypeError: If n is not an integer.
            ValueError: If n is less than 1.
        """
        if not isinstance(n, int):
            raise TypeError("n must be an integer")
        if n < 1:
            raise ValueError("Number of horizontal splits must be at least 1")

        bottom_left = self.vertices[0]
        width = self.width()
        height = self.height()
        sub_height = height / n
        rectangles = []

        for i in range(n):
            bottom_left_i = Point2D((bottom_left.x, bottom_left.y + i * sub_height))
            rectangles.append(Rectangle2D(bottom_left_i, width, sub_height))

        return rectangles

    def split_vertical(self, n: int) -> List["Rectangle2D"]:
        """
        Splits the rectangle vertically into n parts and returns an array of new rectangles.

        Args:
            n (int): Number of parts to split the rectangle into vertically.

        Returns:
            List[Rectangle2D]: A list of n Rectangle2D objects representing the vertical splits.

        Raises:
            TypeError: If n is not an integer.
            ValueError: If n is less than 1.
        """
        if not isinstance(n, int):
            raise TypeError("n must be an integer")
        if n < 1:
            raise ValueError("Number of vertical splits must be at least 1")

        bottom_left = self.vertices[0]
        width = self.width()
        height = self.height()
        sub_width = width / n
        rectangles = []

        for i in range(n):
            bottom_left_i = Point2D((bottom_left.x + i * sub_width, bottom_left.y))
            rectangles.append(Rectangle2D(bottom_left_i, sub_width, height))

        return rectangles

    def subdivide(self, n: int) -> List["Rectangle2D"]:
        """
        Subdivides the rectangle into a grid of n×n sub-rectangles.

        Args:
            n (int): Number of divisions in each direction (creating n² sub-rectangles).

        Returns:
            List[Rectangle2D]: A list of n×n Rectangle2D objects representing the grid of subdivisions.

        Raises:
            TypeError: If n is not an integer.
            ValueError: If n is less than 1.
        """
        if not isinstance(n, int):
            raise TypeError("n must be an integer")
        if n < 1:
            raise ValueError("Number of subdivisions must be at least 1")

        bottom_left = self.vertices[0]
        width = self.width()
        height = self.height()
        sub_width = width / n
        sub_height = height / n
        rectangles = []

        for i in range(n):
            for j in range(n):
                bottom_left_ij = Point2D((bottom_left.x + i * sub_width, bottom_left.y + j * sub_height))
                rectangles.append(Rectangle2D(bottom_left_ij, sub_width, sub_height))

        return rectangles

    def contains_rectangle(self, other: "Rectangle2D") -> bool:
        """
        Checks if another rectangle is fully contained within this rectangle.

        Args:
            other (Rectangle2D): The other rectangle to check.

        Returns:
            bool: True if the other rectangle is fully contained within this rectangle, False otherwise.

        Raises:
            TypeError: If other is not a Rectangle2D instance.
        """
        if not isinstance(other, Rectangle2D):
            raise TypeError("other must be an instance of Rectangle2D")

        # Check if all vertices of the other rectangle are contained in this rectangle
        return all(self.contains_point(vertex) for vertex in other.vertices)

    def intersects_rectangle(self, other: "Rectangle2D") -> bool:
        """
        Checks if this rectangle intersects with another rectangle.

        Args:
            other (Rectangle2D): The other rectangle to check for intersection.

        Returns:
            bool: True if the rectangles intersect, False otherwise.

        Raises:
            TypeError: If other is not a Rectangle2D instance.
        """
        if not isinstance(other, Rectangle2D):
            raise TypeError("other must be an instance of Rectangle2D")

        # Rectangles don't intersect if one is to the left of the other
        if (self.vertices[0].x + self.width() <= other.vertices[0].x or
            other.vertices[0].x + other.width() <= self.vertices[0].x):
            return False

        # Rectangles don't intersect if one is above the other
        if (self.vertices[0].y + self.height() <= other.vertices[0].y or
            other.vertices[0].y + other.height() <= self.vertices[0].y):
            return False

        # If we've reached here, the rectangles must intersect
        return True

    def translate(self, offset_x: float, offset_y: float) -> "Rectangle2D":
        """
        Creates a new rectangle translated by the specified x and y values.

        Overrides Polygon2D.translate so the result stays a Rectangle2D (which
        is axis-aligned and preserves width/height).

        Args:
            offset_x (float): The amount to translate in the x direction.
            offset_y (float): The amount to translate in the y direction.

        Returns:
            Rectangle2D: A new Rectangle2D with the translated position.

        Raises:
            TypeError: If either offset is not a number.
        """
        if not isinstance(offset_x, Real) or not isinstance(offset_y, Real):
            raise TypeError("offset values must be numbers (int or float)")

        return Rectangle2D(self.vertices[0].offset(offset_x, offset_y),
                           self._width, self._height)

    def scale(self, factor: float, center: Optional[Point2D] = None) -> "Rectangle2D":
        """
        Creates a new rectangle scaled by the given factor around a center point.

        Overrides Polygon2D.scale so the result stays a Rectangle2D. The scaled
        rectangle remains axis-aligned; a negative factor mirrors it, and the
        new bottom-left corner / positive dimensions are derived accordingly.

        Args:
            factor (float): The scaling factor (non-zero).
            center (Optional[Point2D]): Center of scaling. Defaults to the rectangle's centroid.

        Returns:
            Rectangle2D: A new scaled Rectangle2D.

        Raises:
            TypeError: If factor is not a number or center is not a Point2D (if provided).
            ValueError: If factor is zero.
        """
        if not isinstance(factor, Real):
            raise TypeError("factor must be a number (int or float)")
        if factor == 0:
            raise ValueError("scaling factor cannot be zero")
        if center is not None and not isinstance(center, Point2D):
            raise TypeError("center must be an instance of Point2D")

        bottom_left = self.vertices[0]
        if center is None:
            center = Point2D((bottom_left.x + self._width / 2,
                              bottom_left.y + self._height / 2))

        def scale_about_center(p: Point2D) -> Point2D:
            return Point2D((center.x + (p.x - center.x) * factor,
                            center.y + (p.y - center.y) * factor))

        scaled_bl = scale_about_center(bottom_left)
        scaled_tr = scale_about_center(
            Point2D((bottom_left.x + self._width, bottom_left.y + self._height)))

        # Take the min corner so the result is a valid (positive-dimension)
        # axis-aligned rectangle even when the factor is negative.
        new_bottom_left = Point2D((min(scaled_bl.x, scaled_tr.x),
                                   min(scaled_bl.y, scaled_tr.y)))
        return Rectangle2D(new_bottom_left,
                           abs(self._width * factor), abs(self._height * factor))

    def rotate(self, angle: float, center: Optional[Point2D] = None) -> Polygon2D:
        """
        Rotates the rectangle, returning a Polygon2D.

        A rotated rectangle is generally not axis-aligned, so it cannot be
        represented as a Rectangle2D (which is defined by a bottom-left corner,
        width, and height). The rotation is delegated to Polygon2D and returns a
        Polygon2D with the four rotated corners.

        Args:
            angle (float): The rotation angle in radians (positive is counterclockwise).
            center (Optional[Point2D]): Center of rotation. Defaults to the centroid.

        Returns:
            Polygon2D: The rotated rectangle as a general polygon.
        """
        return super().rotate(angle, center)

    def area(self) -> float:
        """
        Calculates the area of the rectangle.

        Returns:
            float: The area of the rectangle.
        """
        return self.width() * self.height()

    def perimeter(self) -> float:
        """
        Calculates the perimeter of the rectangle.

        Returns:
            float: The perimeter of the rectangle.
        """
        return 2 * (self.width() + self.height())

    def to_dict(self) -> dict:
        """Returns a JSON-serializable dict representation of this rectangle."""
        return {
            "type": "Rectangle2D",
            "bottom_left": self.vertices[0].to_dict(),
            "width": self._width,
            "height": self._height,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "Rectangle2D":
        """Reconstructs a Rectangle2D from a dict produced by `to_dict`."""
        return cls(Point2D.from_dict(data["bottom_left"]), data["width"], data["height"])
