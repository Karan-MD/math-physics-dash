import unittest

from game.collision import AABB, aabb_intersects, triangle_intersects_aabb


class CollisionTests(unittest.TestCase):
    def test_aabb_intersection_and_edge_touch(self) -> None:
        first = AABB(0.0, 0.0, 10.0, 10.0)
        overlapping = AABB(9.0, 4.0, 5.0, 5.0)
        touching = AABB(10.0, 0.0, 5.0, 5.0)

        self.assertTrue(aabb_intersects(first, overlapping))
        self.assertFalse(aabb_intersects(first, touching))

    def test_triangle_intersection_rejects_bounding_box_false_positive(self) -> None:
        triangle = ((0.0, 10.0), (5.0, 0.0), (10.0, 10.0))
        outside_triangle = AABB(0.5, 0.5, 1.0, 1.0)
        inside_triangle = AABB(4.5, 4.0, 1.0, 1.0)

        self.assertFalse(triangle_intersects_aabb(triangle, outside_triangle))
        self.assertTrue(triangle_intersects_aabb(triangle, inside_triangle))

    def test_aabb_requires_positive_dimensions(self) -> None:
        with self.assertRaises(ValueError):
            AABB(0.0, 0.0, 0.0, 10.0)
