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

# Flat discovery imports a package directory whose name sorts before "test.py" before this module: Python offers
# no earlier project-local hook. Such a package is detected here and fails the run (PHASE4_TEST_SAFETY_V2 §5).
# The same holds for a stray module in this directory that shadows a module imported before this one.
_OWN = {"test.py", "__init__.py", "_qwse_test_policy.py", "_test_registry.py", "conftest.py"}
PREIMPORTED = sorted(n for n, m in list(sys.modules.items())
                     if getattr(m, "__file__", None) and HERE in Path(m.__file__).resolve().parents
                     and not (Path(m.__file__).resolve().parent == HERE and Path(m.__file__).name in _OWN))
policy.install(HERE)


class PolicyGuard(unittest.TestCase):
    def test_guard_installed_restricted_modules_not_imported(self):
        self.assertTrue(policy.STATE["installed"])
        self.assertTrue(any(isinstance(f, policy.Guard) for f in sys.meta_path))
        self.assertNotIn("test_moe_capture", sys.modules)
        self.assertNotIn("tests.test_moe_capture", sys.modules)

    def test_tree_classified_and_nothing_preimported(self):
        self.assertEqual(PREIMPORTED, [], "package code from the tests tree ran before the guard")
        self.assertEqual(policy.classify(HERE)["problems"], [])

    def test_inherited_opt_in_variables_removed(self):
        for k in policy.STATE["removed_env"]:
            self.assertNotIn(k, os.environ)
        self.assertEqual(policy.STATE["allow"], frozenset())


if __name__ == "__main__":
    unittest.main()
