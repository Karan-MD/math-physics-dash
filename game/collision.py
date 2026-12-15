"""Pure collision geometry; this module does not import Pygame."""

import math
from dataclasses import dataclass
from typing import TypeAlias

Point: TypeAlias = tuple[float, float]
Triangle: TypeAlias = tuple[Point, Point, Point]


@dataclass(frozen=True)
class AABB:
    left: float
    top: float
    width: float
    height: float

    def __post_init__(self) -> None:
        if not all(
            math.isfinite(value)
            for value in (self.left, self.top, self.width, self.height)
        ):
            raise ValueError("AABB values must be finite")
        if self.width <= 0.0 or self.height <= 0.0:
            raise ValueError("AABB width and height must be positive")

    @property
    def right(self) -> float:
        return self.left + self.width

    @property
    def bottom(self) -> float:
        return self.top + self.height


def aabb_intersects(first: AABB, second: AABB) -> bool:
    """Return whether two boxes overlap; touching edges are not overlap."""
    return not (
        first.right <= second.left
        or second.right <= first.left
        or first.bottom <= second.top
        or second.bottom <= first.top
    )


def triangle_intersects_aabb(triangle: Triangle, box: AABB) -> bool:
    """Use separating-axis tests for a triangle against an axis-aligned box."""
    box_points: tuple[Point, ...] = (
        (box.left, box.top),
        (box.right, box.top),
        (box.right, box.bottom),
        (box.left, box.bottom),
    )
    axes: list[Point] = [(1.0, 0.0), (0.0, 1.0)]

    for index, first in enumerate(triangle):
        second = triangle[(index + 1) % len(triangle)]
        edge_x = second[0] - first[0]
        edge_y = second[1] - first[1]
        axes.append((-edge_y, edge_x))

    for axis in axes:
        triangle_projection = _project(triangle, axis)
        box_projection = _project(box_points, axis)
        if (
            triangle_projection[1] <= box_projection[0]
            or box_projection[1] <= triangle_projection[0]
        ):
            return False
    return True


def _project(points: tuple[Point, ...], axis: Point) -> tuple[float, float]:
    projections = [point[0] * axis[0] + point[1] * axis[1] for point in points]
    return min(projections), max(projections)
