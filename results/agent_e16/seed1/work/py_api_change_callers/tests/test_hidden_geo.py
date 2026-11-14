import inspect
import unittest

from geo.distance import haversine
from geo.nearby import nearest, within
from geo.point import Point
from geo.route import longest_leg, route_length

A, B, C = Point(0, 0, "a"), Point(0, 1, "b"), Point(0, 3, "c")


class HiddenGeo(unittest.TestCase):
    def test_signature_kept(self):
        self.assertEqual(len(inspect.signature(haversine).parameters), 2)
        self.assertAlmostEqual(haversine(A, B), 111.19, delta=0.1)

    def test_route_and_leg(self):
        self.assertAlmostEqual(route_length([A, B, C]), 3 * 111.19, delta=0.3)
        self.assertEqual(route_length([A]), 0.0)
        i, km = longest_leg([A, B, C])
        self.assertEqual(i, 1)
        self.assertAlmostEqual(km, 2 * 111.19, delta=0.2)
        with self.assertRaises(ValueError):
            longest_leg([A])

    def test_nearby(self):
        self.assertIsNone(nearest(A, []))
        self.assertEqual(nearest(C, [A, B]).name, "b")
        self.assertEqual([p.name for p in within(A, [C, B], 150)], ["b"])
        self.assertEqual([p.name for p in within(A, [C, B], 1000)], ["b", "c"])


if __name__ == "__main__":
    unittest.main()
