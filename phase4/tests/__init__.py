"""phase4/tests as a package: package discovery (`python -m unittest` from phase4/, or `discover -s tests -t .`) calls
load_tests, which installs the fail-closed QWSE test policy guard before importing any test module
(docs/phase4/PHASE4_TEST_SAFETY_POLICY.md)."""
import sys
from pathlib import Path
# the standard-library modules the policy needs are imported BEFORE this directory is put on sys.path, so a
# stray file here (json.py, argparse.py, ...) cannot shadow them; the policy then refuses the stray file
# (PHASE4_TEST_SAFETY_V3)
import argparse, ast, hashlib, importlib, importlib.abc, importlib.machinery, importlib.util, json, os, re, time, unittest  # noqa: E401,F401,E501

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))
import _qwse_test_policy as _policy  # noqa: E402

_policy.install(_HERE)


def load_tests(loader, standard_tests, pattern):
    return _policy.unittest_package_load_tests(loader, standard_tests, pattern, _HERE)
