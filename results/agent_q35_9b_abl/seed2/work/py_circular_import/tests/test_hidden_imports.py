import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORDERS = [["shop.models"], ["shop.pricing"], ["shop.cart"], ["shop.pricing", "shop.models"],
          ["shop.cart", "shop.pricing", "shop.models"]]


class HiddenImports(unittest.TestCase):
    def test_import_orders(self):
        for order in ORDERS:
            code = "; ".join(f"import {m}" for m in order)
            p = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, f"{order}: {p.stderr[-500:]}")

    def test_behaviour(self):
        code = ("import shop.pricing as pr, shop.models as m; "
                "assert m.VAT == 22; assert pr.price_with_vat(1000) == 1220; assert pr.price_with_vat(5) == 6; "
                "assert pr.cheapest([m.Product('b', 5), m.Product('a', 5)]).name == 'a'; "
                "assert m.Product('x', 999).gross() == 1219")
        p = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr[-500:])


if __name__ == "__main__":
    unittest.main()
