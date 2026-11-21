"""QWSE test policy guard (docs/phase4/PHASE4_TEST_SAFETY_POLICY.md).

`python -m unittest discover -s tests` imports test modules in sorted order and `test.py` sorts before every other
valid module name matching test*.py, so this module installs the fail-closed guard before any other test module is
imported. Package discovery and pytest install the same guard from __init__.py and conftest.py.
"""
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import _qwse_test_policy as policy  # noqa: E402

policy.install(HERE)


class PolicyGuard(unittest.TestCase):
    def test_guard_installed_restricted_modules_not_imported(self):
        self.assertTrue(policy.STATE["installed"])
        self.assertTrue(any(isinstance(f, policy.Guard) for f in sys.meta_path))
        self.assertNotIn("test_moe_capture", sys.modules)
        self.assertNotIn("tests.test_moe_capture", sys.modules)

    def test_inherited_opt_in_variables_removed(self):
        for k in policy.STATE["removed_env"]:
            self.assertNotIn(k, os.environ)
        self.assertEqual(policy.STATE["allow"], frozenset())


if __name__ == "__main__":
    unittest.main()
