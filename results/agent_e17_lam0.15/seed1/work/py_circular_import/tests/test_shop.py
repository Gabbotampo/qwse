import unittest

from shop.cart import Cart
from shop.models import Product


class ShopTest(unittest.TestCase):
    def test_gross(self):
        self.assertEqual(Product("pen", 1000).gross(), 1220)

    def test_cart(self):
        c = Cart()
        c.add(Product("pen", 1000), 2)
        c.add(Product("ink", 250))
        self.assertEqual(c.total_gross(), 2440 + 305)
        self.assertEqual(c.cheapest_item().name, "ink")


if __name__ == "__main__":
    unittest.main()
