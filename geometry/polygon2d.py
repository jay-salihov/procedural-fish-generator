from typing import List, Optional
from numbers import Real
import math
from .point2d import Point2D
from .line2d import Line2D

class Polygon2D:
    """
    A class representing a polygon in 2D space defined by a list of vertices.

    Attributes:
        vertices (List[Point2D]): A list of Point2D objects defining the vertices of the polygon.

    Methods:
        __repr__: Returns a string representation of the Polygon2D instance.
        copy: Returns a new instance of Polygon2D with the same vertices.
        area: Calculates the area of the polygon using the Shoelace formula.
        perimeter: Calculates the perimeter of the polygon.
        contains_point: Checks if a point is inside the polygon using ray-casting algorithm.
        get_edges: Returns a list of Line2D objects representing the edges of the polygon.
        check_self_intersection: Checks if the polygon has self-intersections.
        translate: Creates a new polygon translated by the specified x and y values.
        scale: Creates a new polygon scaled by the given factor around a center point.
        rotate: Creates a new polygon rotated by the given angle around a center point.
    """
    def __init__(self, vertices: List[Point2D], allow_self_intersection: bool = False) -> None:
        """
        Initializes a new Polygon2D instance with the given vertices.

        Args:
            vertices (List[Point2D]): A list of Point2D objects defining the vertices of the polygon.
            allow_self_intersection (bool, optional): Whether to allow self-intersecting polygons. Defaults to False.

        Raises:
            TypeError: If vertices is not a list of Point2D instances.
            ValueError: If there are fewer than 3 vertices.
            ValueError: If allow_self_intersection is False and the polygon self-intersects.
        """
        if not isinstance(vertices, list):
            raise TypeError("vertices must be a list")
        if len(vertices) < 3:
            raise ValueError("A polygon must have at least 3 vertices")
        if not all(isinstance(v, Point2D) for v in vertices):
            raise TypeError("All vertices must be instances of Point2D")

        if not allow_self_intersection and Polygon2D.check_self_intersection(vertices):
            raise ValueError("Self-intersecting polygons are not allowed")

        # Copy vertices so later external mutation of the source list/points
        # cannot bleed into this polygon (consistent with the immutable design).
        self.vertices = [vertex.copy() for vertex in vertices]

    def __repr__(self) -> str:
        """
        Returns a string representation of the Polygon2D instance.

        Returns:
            str: A string representation of the Polygon2D.
        """
        vertices_str = ", ".join([str(vertex) for vertex in self.vertices])
        return f"Polygon2D(vertices=[{vertices_str}])"

    def copy(self) -> "Polygon2D":
        """
        Creates and returns a new Polygon2D instance with the same vertices.

        Returns:
            Polygon2D: A new Polygon2D object with copies of the original vertices.
        """
        return Polygon2D([vertex.copy() for vertex in self.vertices])

    def area(self) -> float:
        """
        Calculates the area of the polygon using the Shoelace formula.

        Returns:
            float: The area of the polygon.
        """
        n = len(self.vertices)
        area = 0.0
        for i in range(n):
            j = (i + 1) % n
            area += self.vertices[i].x * self.vertices[j].y
            area -= self.vertices[j].x * self.vertices[i].y
        return abs(area) / 2.0

    def perimeter(self) -> float:
        """
        Calculates the perimeter of the polygon.

        Returns:
            float: The perimeter of the polygon.
        """
        n = len(self.vertices)
        perimeter = 0.0
        for i in range(n):
            j = (i + 1) % n
            dx = self.vertices[j].x - self.vertices[i].x
            dy = self.vertices[j].y - self.vertices[i].y
            perimeter += math.sqrt(dx**2 + dy**2)
        return perimeter

    def contains_point(self, point: Point2D) -> bool:
        """
        Checks if a point is inside the polygon using ray-casting algorithm.

        Args:
            point (Point2D): The point to check.

        Returns:
            bool: True if the point is inside the polygon, False otherwise.

        Raises:
            TypeError: If point is not a Point2D instance.
        """
        if not isinstance(point, Point2D):
            raise TypeError("point must be an instance of Point2D")

        n = len(self.vertices)
        inside = False

        # Ray-casting algorithm
        for i in range(n):
            j = (i + 1) % n
            vi = self.vertices[i]
            vj = self.vertices[j]

            # Check if point is on an edge
            if (vi.y == point.y and vj.y == point.y and
                min(vi.x, vj.x) <= point.x <= max(vi.x, vj.x)):
                return True

            # Check if ray from point crosses this edge
            if ((vi.y > point.y) != (vj.y > point.y)) and \
               (point.x < (vj.x - vi.x) * (point.y - vi.y) / (vj.y - vi.y) + vi.x):
                inside = not inside

        return inside

    def get_edges(self) -> List[Line2D]:
        """
        Returns a list of Line2D objects representing the edges of the polygon.

        Returns:
            List[Line2D]: A list of Line2D objects for each edge of the polygon.
        """
        n = len(self.vertices)
        edges = []
        for i in range(n):
            j = (i + 1) % n
            edges.append(Line2D(self.vertices[i], self.vertices[j]))
        return edges

    def distance_to_point(self, point: Point2D) -> float:
        """
        Distance from a point to the polygon.

        Returns 0.0 if the point is inside (or on) the polygon; otherwise the
        distance to the nearest edge.

        Args:
            point (Point2D): The query point.

        Returns:
            float: The distance to the polygon (0.0 if contained).

        Raises:
            TypeError: If point is not a Point2D instance.
        """
        if not isinstance(point, Point2D):
            raise TypeError("point must be an instance of Point2D")

        if self.contains_point(point):
            return 0.0
        return min(edge.segment_distance_to_point(point) for edge in self.get_edges())

    @staticmethod
    def check_self_intersection(vertices: List[Point2D]) -> bool:
        """
        Checks whether a sequence of vertices forms a self-intersecting polygon.

        Args:
            vertices (List[Point2D]): The vertices to check for self-intersection.

        Returns:
            bool: True if the polygon has self-intersections, False otherwise.
        """
        n = len(vertices)
        for i in range(n):
            i_next = (i + 1) % n
            line1 = Line2D(vertices[i], vertices[i_next])

            for j in range(i + 2, n):
                j_next = (j + 1) % n
                # Skip adjacent edges and the case where the last edge meets the first
                if j_next == i:
                    continue

                line2 = Line2D(vertices[j], vertices[j_next])
                if line1.intersection(line2) is not None:
                    return True

        return False

    def translate(self, offset_x: float, offset_y: float) -> "Polygon2D":
        """
        Creates a new polygon translated by the specified x and y values.

        Args:
            offset_x (float): The amount to translate in the x direction.
            offset_y (float): The amount to translate in the y direction.

        Returns:
            Polygon2D: A new Polygon2D with translated vertices.

        Raises:
            TypeError: If either offset is not a number.
        """
        if not isinstance(offset_x, Real) or not isinstance(offset_y, Real):
            raise TypeError("offset values must be numbers (int or float)")

        new_vertices = [vertex.offset(offset_x, offset_y) for vertex in self.vertices]
        return Polygon2D(new_vertices)

    def scale(self, factor: float, center: Optional[Point2D] = None) -> "Polygon2D":
        """
        Creates a new polygon scaled by the given factor around a center point.

        Args:
            factor (float): The scaling factor.
            center (Optional[Point2D]): The center point for scaling. If None, the centroid is used.

        Returns:
            Polygon2D: A new Polygon2D with scaled vertices.

        Raises:
            TypeError: If factor is not a number or center is not a Point2D instance (if provided).
            ValueError: If factor is zero.
        """
        if not isinstance(factor, Real):
            raise TypeError("factor must be a number (int or float)")
        if factor == 0:
            raise ValueError("scaling factor cannot be zero")
        if center is not None and not isinstance(center, Point2D):
            raise TypeError("center must be an instance of Point2D")

        # Use centroid if no center is provided
        if center is None:
            # Calculate centroid
            cx = sum(vertex.x for vertex in self.vertices) / len(self.vertices)
            cy = sum(vertex.y for vertex in self.vertices) / len(self.vertices)
            center = Point2D((cx, cy))

        new_vertices = []
        for vertex in self.vertices:
            # Vector from center to vertex
            dx = vertex.x - center.x
            dy = vertex.y - center.y

            # Scale and add back to center
            new_x = center.x + dx * factor
            new_y = center.y + dy * factor
            new_vertices.append(Point2D((new_x, new_y)))

        return Polygon2D(new_vertices)

    def to_dict(self) -> dict:
        """Returns a JSON-serializable dict representation of this polygon."""
        return {"type": "Polygon2D", "vertices": [v.to_dict() for v in self.vertices]}

    @classmethod
    def from_dict(cls, data: dict) -> "Polygon2D":
        """Reconstructs a Polygon2D from a dict produced by `to_dict`."""
        return cls([Point2D.from_dict(v) for v in data["vertices"]])

    def rotate(self, angle: float, center: Optional[Point2D] = None) -> "Polygon2D":
        """
        Creates a new polygon rotated by the given angle around a center point.

        Args:
            angle (float): The rotation angle in radians (positive is counterclockwise).
            center (Optional[Point2D]): The center point for rotation. If None, the centroid is used.

        Returns:
            Polygon2D: A new Polygon2D with rotated vertices.

        Raises:
            TypeError: If angle is not a number or center is not a Point2D instance (if provided).
        """
        if not isinstance(angle, Real):
            raise TypeError("angle must be a number (int or float)")
        if center is not None and not isinstance(center, Point2D):
            raise TypeError("center must be an instance of Point2D")

        # Use centroid if no center is provided
        if center is None:
            # Calculate centroid
            cx = sum(vertex.x for vertex in self.vertices) / len(self.vertices)
            cy = sum(vertex.y for vertex in self.vertices) / len(self.vertices)
            center = Point2D((cx, cy))

        new_vertices = []
        cos_angle = math.cos(angle)
        sin_angle = math.sin(angle)

        for vertex in self.vertices:
            # Vector from center to vertex
            dx = vertex.x - center.x
            dy = vertex.y - center.y

            # Rotate and add back to center
            new_x = center.x + dx * cos_angle - dy * sin_angle
            new_y = center.y + dx * sin_angle + dy * cos_angle
            new_vertices.append(Point2D((new_x, new_y)))

        return Polygon2D(new_vertices)
