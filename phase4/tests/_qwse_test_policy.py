"""Fail-closed test selection for phase4/tests (docs/phase4/PHASE4_TEST_SAFETY_POLICY.md).

Every test module of this directory must be listed in _test_registry.py with the sha256 of the file it was reviewed
at and an explicit category for every test. Only `safe_synthetic` tests run by default. A module that is missing from
the registry, changed since its review (sha256), or whose tests differ from the registered ones is refused without
being executed.

The guard is installed by every collection path of the directory:
- `python -m unittest discover -s tests` (flat discovery): by `test.py`, the first module unittest imports;
- `python -m unittest` / `discover -s tests -t .` (package discovery): by `__init__.py`;
- pytest: by the root and directory `conftest.py`;
- the official command `scripts/run_safe_tests.sh`: by this module's `run` command.

Installing the guard removes every inherited `QWSE_*` variable from this process's environment, so no opt-in can
come from the shell. Restricted categories can only be enabled by the `run` command, one category at a time, with a
written authorisation and the hash of the selection it prints first. `heldout_access` can never be enabled.

The registry is parsed with ast.literal_eval and test modules are scanned with ast: deciding never imports a test.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import importlib
import importlib.abc
import importlib.machinery
import importlib.util
import json
import os
import re
import sys
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
REGISTRY_FILE = HERE / "_test_registry.py"
SAFE = "safe_synthetic"
RESTRICTED = ("external_tool_execution", "real_model_metadata", "real_weight_access", "inference", "network_access")
HELDOUT = "heldout_access"
CATEGORIES = (SAFE, *RESTRICTED, HELDOUT)
GUARD = "test.py"                      # sorts before every other valid unittest module name matching test*.py
INFRA = {"__init__.py", "conftest.py", "_qwse_test_policy.py", "_test_registry.py"}
IMPORT_MODES = ("safe", "never")


class PolicyError(Exception):
    pass


def sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def is_test_file(name: str) -> bool:
    """unittest's test*.py and pytest's test_*.py / *_test.py."""
    return name.endswith(".py") and (name.startswith("test") or name.endswith("_test.py"))


def load_registry(path: Path = REGISTRY_FILE) -> dict:
    tree = ast.parse(Path(path).read_text())
    nodes = [n for n in tree.body if isinstance(n, ast.Assign) and [getattr(t, "id", None) for t in n.targets] == ["REGISTRY"]]
    if len(nodes) != 1 or len(tree.body) != sum(isinstance(n, (ast.Assign, ast.Expr)) for n in tree.body):
        raise PolicyError(f"{path}: must contain only a docstring and one REGISTRY = {{...}} literal")
    reg = ast.literal_eval(nodes[0].value)
    if not isinstance(reg, dict):
        raise PolicyError("REGISTRY is not a dict")
    for name, e in reg.items():
        if not (isinstance(e, dict) and set(e) == {"sha256", "import", "notes", "tests"}):
            raise PolicyError(f"{name}: entry needs exactly sha256, import, notes, tests")
        if e["import"] not in IMPORT_MODES or not re.fullmatch(r"[0-9a-f]{64}", e["sha256"]):
            raise PolicyError(f"{name}: bad import mode or sha256")
        for tid, cats in e["tests"].items():
            if not (isinstance(cats, list) and cats and set(cats) <= set(CATEGORIES)):
                raise PolicyError(f"{name}::{tid}: unknown or empty categories {cats!r}")
            if SAFE in cats and len(cats) > 1:
                raise PolicyError(f"{name}::{tid}: safe_synthetic cannot be combined")
        if e["import"] == "never" and any(c == [SAFE] for c in e["tests"].values()):
            raise PolicyError(f"{name}: import 'never' with safe tests")
    return reg


def scan(path: Path) -> list[str]:
    """Test ids (Class.method, or function) defined in a module, read with ast only."""
    tree = ast.parse(Path(path).read_text())
    ids = []
    for n in tree.body:
        if isinstance(n, ast.ClassDef):
            ids += [f"{n.name}.{m.name}" for m in n.body
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.name.startswith("test")]
        elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("test"):
            ids.append(n.name)
        elif isinstance(n, ast.FunctionDef) and n.name == "load_tests":
            ids.append("<load_tests>")              # dynamic test loading is never classified
    return ids


def classify(tests_dir: Path = HERE, registry: dict | None = None) -> dict:
    """Static classification of every test module: {"modules": {...}, "problems": [...]}."""
    tests_dir = Path(tests_dir)
    reg = load_registry(tests_dir / "_test_registry.py") if registry is None else registry
    problems, modules = [], {}
    for p in sorted(tests_dir.iterdir()):
        if p.is_dir():
            if p.name != "__pycache__":
                problems.append(f"{p.name}/: unexpected directory (tests must be flat modules)")
            continue
        if not is_test_file(p.name) or p.name in INFRA:
            continue
        e = reg.get(p.name)
        if e is None:
            problems.append(f"{p.name}: unclassified (not in the registry)")
            modules[p.name] = {"status": "unclassified", "tests": {i: None for i in scan(p)}}
            continue
        actual, found = sha256(p), scan(p)
        status = "ok"
        if actual != e["sha256"]:
            status = "stale"
            problems.append(f"{p.name}: changed since its classification (sha256 {actual[:16]}…, registered "
                            f"{e['sha256'][:16]}…)")
        elif set(found) != set(e["tests"]) or len(found) != len(set(found)):
            status = "mismatch"
            problems.append(f"{p.name}: tests differ from the registry (unlisted {sorted(set(found) - set(e['tests']))}, "
                            f"missing {sorted(set(e['tests']) - set(found))})")
        modules[p.name] = {"status": status, "import": e["import"], "tests": dict(e["tests"])}
    for name in sorted(set(reg) - set(modules)):
        problems.append(f"{name}: registered but missing")
    if GUARD not in modules:
        problems.append(f"{GUARD}: the guard module is missing")
    return {"modules": modules, "problems": problems}


def allowed(cats, allow=frozenset()) -> bool:
    return bool(cats) and HELDOUT not in cats and all(c == SAFE or c in allow for c in cats)


def check_allow(allow) -> frozenset:
    allow = frozenset(allow)
    if HELDOUT in allow:
        raise PolicyError("heldout_access can never be enabled")
    bad = allow - set(RESTRICTED)
    if bad:
        raise PolicyError(f"unknown categories {sorted(bad)}")
    return allow


def plan(tests_dir: Path = HERE, allow=frozenset(), registry: dict | None = None) -> dict:
    allow = check_allow(allow)
    c = classify(tests_dir, registry)
    selected, excluded = [], {}
    for mod, m in c["modules"].items():
        for tid, cats in m["tests"].items():
            key = f"{mod[:-3]}.{tid}"
            if m["status"] == "ok" and allowed(cats, allow) and m["import"] == "safe":
                selected.append(key)
            elif m["status"] == "ok" and allowed(cats, allow):
                excluded[key] = ["import never"]
            else:
                excluded[key] = cats if m["status"] == "ok" else [m["status"]]
    body = {"allow": sorted(allow), "selected": selected, "excluded": excluded,
            "registry_sha256": sha256(Path(tests_dir) / "_test_registry.py")}
    body["selection_sha256"] = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
    body["problems"] = c["problems"]
    return body


# ---------------------------------------------------------------------------------------------------- the guard
STATE = {"installed": False, "allow": frozenset(), "removed_env": [], "refused": [], "excluded_modules": []}


def sanitize_env(environ=None) -> list[str]:
    """Remove every inherited QWSE_* variable (process-local; the user's session is not touched)."""
    environ = os.environ if environ is None else environ
    removed = sorted(k for k in environ if k.startswith("QWSE_"))
    for k in removed:
        del environ[k]
    return removed


def _stub_skip(reason):
    def test(self):
        raise unittest.SkipTest(reason)
    return test


def _stub_refuse(reason):
    def test(self):
        self.fail(reason)
    return test


class _RaiseLoader(importlib.abc.Loader):
    """Stands in for a test module that must not run: its file is never executed."""

    def __init__(self, exc):
        self.exc = exc

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        raise self.exc


class _PatchLoader(importlib.abc.Loader):
    """Executes a reviewed module, then replaces every test that is not selected."""

    def __init__(self, inner, entry, allow):
        self.inner, self.entry, self.allow = inner, entry, allow

    def create_module(self, spec):
        return self.inner.create_module(spec)

    def __getattr__(self, name):                  # get_source, get_filename, ... for tracebacks
        return getattr(self.inner, name)

    def exec_module(self, module):
        self.inner.exec_module(module)
        names = unittest.TestLoader().getTestCaseNames
        for obj in list(vars(module).values()):
            if not (isinstance(obj, type) and issubclass(obj, unittest.TestCase) and obj.__module__ == module.__name__):
                continue
            for name in names(obj):
                tid, cats = f"{obj.__name__}.{name}", self.entry["tests"].get(f"{obj.__name__}.{name}")
                if cats is None:
                    setattr(obj, name, _stub_refuse(f"QWSE test policy: {tid} is unclassified"))
                elif not allowed(cats, self.allow):
                    setattr(obj, name, _stub_skip(f"QWSE test policy: excluded ({', '.join(cats)})"))


class Guard(importlib.abc.MetaPathFinder):
    def __init__(self, tests_dir: Path, allow: frozenset):
        self.tests_dir, self.allow = Path(tests_dir).resolve(), allow
        self.classification = classify(self.tests_dir)

    def find_spec(self, fullname, path, target=None):
        base = fullname.rpartition(".")[2]
        if not is_test_file(base + ".py"):
            return None
        spec = importlib.machinery.PathFinder.find_spec(fullname, path)
        if spec is None or not spec.origin or not spec.origin.endswith(".py"):
            return None
        origin = Path(spec.origin).resolve()
        if origin.parent != self.tests_dir or origin.name == GUARD:
            return None
        m = self.classification["modules"].get(origin.name)
        if m is None or m["status"] != "ok":
            why = "unclassified" if m is None else m["status"]
            STATE["refused"].append(origin.name)
            spec.loader = _RaiseLoader(ImportError(f"QWSE test policy: {origin.name} refused ({why}); not executed"))
            return spec
        entry = {"tests": m["tests"]}
        if m["import"] == "never" or not any(allowed(c, self.allow) for c in m["tests"].values()):
            STATE["excluded_modules"].append(origin.name)
            cats = sorted({c for cs in m["tests"].values() for c in cs})
            spec.loader = _RaiseLoader(unittest.SkipTest(f"QWSE test policy: {origin.name} excluded "
                                                         f"({', '.join(cats)}); not imported"))
            return spec
        spec.loader = _PatchLoader(spec.loader, entry, self.allow)
        return spec


def install(tests_dir: Path = HERE) -> Guard:
    """Idempotent. Never enables a restricted category (see run --allow)."""
    STATE["removed_env"] = sorted(set(STATE["removed_env"]) | set(sanitize_env()))
    for f in sys.meta_path:
        if isinstance(f, Guard) and f.tests_dir == Path(tests_dir).resolve():
            return f
    g = Guard(tests_dir, STATE["allow"])
    sys.meta_path.insert(0, g)
    STATE["installed"] = True
    return g


def unittest_package_load_tests(loader, standard_tests, pattern, tests_dir: Path = HERE):
    """load_tests for __init__.py: flat discovery of this directory with the guard installed."""
    install(tests_dir)
    return loader.discover(start_dir=str(tests_dir), pattern=pattern or "test*.py", top_level_dir=str(tests_dir))


# ---------------------------------------------------------------------------------------------------- pytest hooks
def pytest_ignore(collection_path, repo_root: Path, tests_dir: Path = HERE) -> bool:
    """True = pytest must not collect (or import) this path."""
    p, tests_dir = Path(collection_path).resolve(), Path(tests_dir).resolve()
    if p == tests_dir:
        return False
    if p.is_dir():
        return not (tests_dir.is_relative_to(p) and p.is_relative_to(Path(repo_root).resolve()))
    if p.parent != tests_dir or not is_test_file(p.name) or p.name in INFRA:
        return True
    m = classify(tests_dir)["modules"].get(p.name)
    return not (m and m["status"] == "ok" and m["import"] == "safe"
                and any(allowed(c, STATE["allow"]) for c in m["tests"].values()))


def pytest_partition(nodeids, tests_dir: Path = HERE):
    """Split pytest node ids into (selected, excluded, unclassified)."""
    mods = classify(tests_dir)["modules"]
    keep, drop, unknown = [], [], []
    for nid in nodeids:
        file, _, rest = nid.partition("::")
        m = mods.get(Path(file).name)
        cats = m["tests"].get(rest.replace("::", ".").split("[")[0]) if m and m["status"] == "ok" else None
        if cats is None:
            unknown.append(nid)
        elif allowed(cats, STATE["allow"]):
            keep.append(nid)
        else:
            drop.append(nid)
    return keep, drop, unknown


# ---------------------------------------------------------------------------------------------------- official runner
def _state_dir() -> Path:
    base = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state") / "qwse" / "test-runs"
    d = base / time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    d.mkdir(parents=True, exist_ok=False)
    os.chmod(d, 0o700)
    return d


def _print_plan(p):
    print(f"selected {len(p['selected'])} tests; excluded {len(p['excluded'])}; allow {p['allow'] or 'none'}")
    for k, v in sorted(p["excluded"].items()):
        print(f"  excluded {k}: {', '.join(v)}")
    for pr in p["problems"]:
        print(f"  PROBLEM {pr}")
    print(f"selection sha256 {p['selection_sha256']}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="QWSE Phase 4 fail-closed test runner")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("plan", help="print the selection, run nothing")
    r = sub.add_parser("run", help="run the selected tests")
    r.add_argument("--allow", action="append", default=[], choices=[*RESTRICTED, HELDOUT],
                   help="enable one restricted category (repeat per category); needs --authorisation and --confirm")
    r.add_argument("--authorisation", default="", help="the owner's written authorisation for --allow")
    r.add_argument("--confirm", default="", help="the selection sha256 printed by the same command without it")
    a = ap.parse_args(argv)
    sys.modules.setdefault("_qwse_test_policy", sys.modules[__name__])   # one STATE for the runner and test.py
    removed = sanitize_env()
    try:
        allow = check_allow(getattr(a, "allow", []))
        p = plan(HERE, allow)
    except PolicyError as e:
        print(f"REFUSED: {e}", file=sys.stderr)
        return 3
    _print_plan(p)
    if removed:
        print(f"ignored inherited variables: {', '.join(removed)}")
    if p["problems"]:
        print("REFUSED: unclassified, changed or mismatching test modules (nothing run)", file=sys.stderr)
        return 3
    if a.cmd == "plan":
        return 0
    if allow:
        if len(a.authorisation.strip()) < 20:
            print("REFUSED: --allow needs --authorisation with the owner's written authorisation", file=sys.stderr)
            return 3
        if a.confirm != p["selection_sha256"]:
            print("PRE-CHECK: review the selection above, then repeat with --confirm " + p["selection_sha256"],
                  file=sys.stderr)
            return 4
    STATE["allow"] = allow
    STATE["removed_env"] = removed
    install(HERE)
    out = _state_dir()
    (out / "selection.json").write_text(json.dumps({**p, "authorisation": a.authorisation, "removed_env": removed,
                                                    "started": time.strftime("%FT%TZ", time.gmtime())}, indent=1))
    sys.path.insert(0, str(HERE))
    loader, suite, wanted = unittest.TestLoader(), unittest.TestSuite(), set(p["selected"])
    for mod in sorted({k.split(".")[0] for k in wanted}):
        for case in _flatten(loader.loadTestsFromModule(importlib.import_module(mod))):
            if case.id() in wanted:
                suite.addTest(case)
    loaded = {c.id() for c in _flatten(suite)}
    if loaded != wanted:
        print(f"REFUSED: loaded tests differ from the plan: {sorted(loaded ^ wanted)[:10]}", file=sys.stderr)
        return 3
    with open(out / "output.log", "w") as log:
        res = unittest.TextTestRunner(stream=_Tee(sys.stderr, log), verbosity=2).run(suite)
    code = 0 if res.wasSuccessful() else 1
    (out / "result.json").write_text(json.dumps({"exit": code, "run": res.testsRun, "failures": len(res.failures),
                                                 "errors": len(res.errors), "skipped": len(res.skipped),
                                                 "excluded": len(p["excluded"]), "selected": len(wanted),
                                                 "ended": time.strftime("%FT%TZ", time.gmtime())}, indent=1))
    print(f"records: {out}")
    return code


def _flatten(s):
    for t in s:
        if isinstance(t, unittest.TestSuite):
            yield from _flatten(t)
        else:
            yield t


class _Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, s):
        for st in self.streams:
            st.write(s)

    def flush(self):
        for st in self.streams:
            st.flush()


if __name__ == "__main__":
    raise SystemExit(main())
