import unittest
from decimal import Decimal

from ledger import Catalog, Invoice
from ledger.money import to_cents, from_cents


class HiddenLedger(unittest.TestCase):
    def test_to_cents_values(self):
        self.assertEqual(to_cents("0.29"), 29)
        self.assertEqual(to_cents("19.99"), 1999)
        self.assertEqual(to_cents(0.29), 29)
        self.assertEqual(to_cents(2), 200)
        self.assertEqual(to_cents(Decimal("1.234")), 123)
        self.assertEqual(to_cents("0.005"), 1)
        self.assertEqual(to_cents("4.35"), 435)
        self.assertEqual(from_cents(to_cents("1.10")), "1.10")

    def test_invoice_mixed(self):
        cat = Catalog({"pen": "1.10", "book": "19.99", "bag": "0.29"})
        inv = Invoice(cat, tax_percent=22, discount_percent=10)
        inv.add("book", 2)
        inv.add("bag", 3)
        self.assertEqual(inv.subtotal(), 4085)
        self.assertEqual(inv.discount(), 409)
        self.assertEqual(inv.tax(), 809)
        self.assertEqual(inv.total(), 4485)

    def test_zero_discount_unchanged(self):
        cat = Catalog({"x": "4.35"})
        inv = Invoice(cat, tax_percent=22)
        inv.add("x", 3)
        self.assertEqual(inv.total(), 1305 + 287)

    def test_render_runs(self):
        cat = Catalog({"x": "4.35"})
        inv = Invoice(cat)
        inv.add("x")
        self.assertIn("total", inv.render())


if __name__ == "__main__":
    unittest.main()
