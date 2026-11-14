import unittest

from crm.reports import plan_report
from crm.service import greeting, is_active


class ServiceTest(unittest.TestCase):
    def test_greeting(self):
        self.assertEqual(greeting(1), "Hello Ada!")

    def test_active(self):
        self.assertTrue(is_active(1))
        self.assertFalse(is_active(2))
        self.assertFalse(is_active(99))

    def test_report(self):
        self.assertEqual(plan_report([1, 2, 3, 4]), {"pro": 1, "free": 1})


if __name__ == "__main__":
    unittest.main()
