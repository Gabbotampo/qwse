import unittest

from geo.distance import haversine
from geo.nearby import nearest, within
from geo.point import Point
from geo.route import route_length

ROME = Point(41.9028, 12.4964, "Rome")
MILAN = Point(45.4642, 9.19, "Milan")
NAPLES = Point(40.8518, 14.2681, "Naples")


class GeoTest(unittest.TestCase):
    def test_haversine(self):
        self.assertAlmostEqual(haversine(ROME, MILAN), 477.0, delta=2)

    def test_route(self):
        self.assertAlmostEqual(route_length([MILAN, ROME, NAPLES]), 477 + 189, delta=4)

    def test_nearest(self):
        self.assertEqual(nearest(ROME, [MILAN, NAPLES]).name, "Naples")
        self.assertEqual([p.name for p in within(ROME, [MILAN, NAPLES], 500)], ["Naples", "Milan"])


if __name__ == "__main__":
    unittest.main()
