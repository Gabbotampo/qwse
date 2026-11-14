import unittest
import warnings
from pathlib import Path

import crm
from crm import api
from crm.reports import plan_report
from crm.service import greeting, is_active

ROOT = Path(__file__).resolve().parents[1]


class HiddenRename(unittest.TestCase):
    def test_new_name(self):
        self.assertEqual(api.fetch_user(1)["name"], "Ada")
        self.assertEqual(crm.fetch_user(2, include_inactive=True)["name"], "Linus")
        with self.assertRaises(api.NotFound):
            api.fetch_user(2)

    def test_alias_warns_and_forwards(self):
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            u = api.fetch_usr(2, include_inactive=True)
        self.assertEqual(u["name"], "Linus")
        self.assertTrue(any(issubclass(x.category, DeprecationWarning) for x in w))
        with warnings.catch_warnings(record=True):
            warnings.simplefilter("always")
            self.assertEqual(crm.fetch_usr(3)["name"], "Grace")

    def test_internal_code_uses_new_name(self):
        with warnings.catch_warnings():
            warnings.simplefilter("error", DeprecationWarning)
            self.assertEqual(greeting(3), "Hello Grace!")
            self.assertFalse(is_active(2))
            self.assertEqual(plan_report([1, 3]), {"pro": 1, "free": 1})
        for f in ("service.py", "reports.py"):
            self.assertNotIn("fetch_usr", (ROOT / "crm" / f).read_text(), f)

    def test_exports(self):
        self.assertIn("fetch_user", crm.__all__)


if __name__ == "__main__":
    unittest.main()
