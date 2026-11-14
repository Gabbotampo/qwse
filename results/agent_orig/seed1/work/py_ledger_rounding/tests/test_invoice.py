import unittest

from ledger import Catalog, Invoice
from ledger.money import to_cents

CAT = Catalog({"pen": "1.10", "book": "19.99", "bag": "0.29"})


class InvoiceTest(unittest.TestCase):
    def test_to_cents(self):
        self.assertEqual(to_cents("19.99"), 1999)

    def test_no_discount(self):
        inv = Invoice(CAT, tax_percent=10)
        inv.add("pen", 2)
        self.assertEqual(inv.total(), 242)

    def test_discount_before_tax(self):
        inv = Invoice(CAT, tax_percent=20, discount_percent=50)
        inv.add("pen", 10)
        self.assertEqual(inv.subtotal(), 1100)
        self.assertEqual(inv.discount(), 550)
        self.assertEqual(inv.tax(), 110)
        self.assertEqual(inv.total(), 660)


if __name__ == "__main__":
    unittest.main()
