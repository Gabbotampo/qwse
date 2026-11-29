"""pytest: collect only safe_synthetic tests of this directory (docs/phase4/PHASE4_TEST_SAFETY_POLICY.md).

Restricted and unclassified modules are never imported (pytest_ignore_collect); restricted tests of mixed modules are
deselected; any unclassified, changed or mismatching module stops the session before a test runs. Inherited QWSE_*
variables are removed from this process. The same hooks are in the repository-root conftest.py."""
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
_REPO = _HERE.parents[1]


def pytest_ignore_collect(collection_path, config):
    return True if _policy.pytest_ignore(collection_path, _REPO, _HERE) else None


def pytest_sessionstart(session):
    problems = _policy.classify(_HERE)["problems"]
    if problems:
        import pytest
        pytest.exit("QWSE test policy: " + "; ".join(problems), returncode=3)


def pytest_collection_modifyitems(session, config, items):
    keep, drop, unknown = _policy.pytest_partition([i.nodeid for i in items], _HERE)
    if unknown:
        import pytest
        raise pytest.UsageError("QWSE test policy: unclassified tests " + ", ".join(unknown[:10]))
    if drop:
        dropped = set(drop)
        config.hook.pytest_deselected(items=[i for i in items if i.nodeid in dropped])
        items[:] = [i for i in items if i.nodeid not in dropped]
