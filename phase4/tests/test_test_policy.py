"""Fail-closed test policy (docs/phase4/PHASE4_TEST_SAFETY_POLICY.md), synthetic only.

Fixture directories hold copies of the guard, the policy module and a synthetic registry next to fake test modules;
a fake restricted or unclassified module writes a marker file when imported or run, so a missing marker proves it
was never executed. The real registry is checked statically (ast only: no restricted module is imported). No real
model, tool binary, network or held-out data is involved, and no restricted category is ever enabled."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import _qwse_test_policy as policy  # noqa: E402

# the restricted tests of the real directory, by static review (PHASE4_TEST_INVENTORY.md)
EXPECTED_RESTRICTED = {
    "test_moe_capture.TestCapture.test_capture_matches_numpy_router":
        ["external_tool_execution", "real_model_metadata", "inference"],
    "test_moe_capture.TestGGUFPrune.test_prune_runs_and_routes_among_kept":
        ["external_tool_execution", "real_model_metadata", "inference"],
    "test_moe_capture.TestGGUFPruneQuantised.test_full_verification_q4_k_and_q6_k":
        ["external_tool_execution", "real_model_metadata", "inference"],
    "test_moe_capture.TestGGUFPruneQuantised.test_noop_keeps_model_identical":
        ["external_tool_execution", "real_model_metadata", "inference"],
    "test_moe_capture.TestCheckSource.test_structural_and_deep_check_on_quantised":
        ["external_tool_execution", "real_model_metadata"],
    "test_reason_dev.TestReasonDev.test_tokens_and_repetition": ["external_tool_execution", "real_model_metadata"],
    "test_stream.TestStreamReal.test_real_prune_and_expert_merge": ["network_access", "real_weight_access"],
    "test_stream.TestGraftReal.test_graft_rows_and_rollback_on_real_tensors": ["network_access", "real_weight_access"],
    "test_dev_sets.TestDevSets.test_agent_dev_self_test": ["external_tool_execution", "heldout_access"],
    "test_dev_sets.TestDevSets.test_zh_dev": ["external_tool_execution"],
    "test_dev_sets.TestDevSets.test_ctx32k": ["external_tool_execution"],
    "test_private_harness.Snapshots.test_real_inventory_is_authorised": ["heldout_access"],
    "test_reason_dev_private.NativeManifest.test_frozen_and_reverified": ["external_tool_execution"],
    "test_reason_dev_private.NativeManifest.test_drift_detected": ["external_tool_execution"],
    "test_reason_dev_private.NativeManifest.test_private_copies_and_vendored_python": ["heldout_access"],
    "test_thermal_guard.Logic.test_real_sensor_discovery": ["environmental_diagnostic"],
}
GATED = {k.split(".")[0] + ".py" for k in EXPECTED_RESTRICTED}


def clean_env(**extra):
    env = {k: v for k, v in os.environ.items() if k not in ("LD_LIBRARY_PATH", "PYTHONPATH")}
    env.update(extra)
    return env


class Fixture:
    """A synthetic tests directory: guard, policy, registry and fake modules."""

    def __init__(self, base: Path, name: str = "tests", package: bool = False):
        self.d = base / name
        self.d.mkdir(parents=True)
        self.marks = base / "marks"
        self.marks.mkdir(exist_ok=True)
        for f in ("_qwse_test_policy.py", "test.py") + (("__init__.py",) if package else ()):
            shutil.copy2(HERE / f, self.d / f)
        m = str(self.marks)
        mark = f"def mark(n):\n    open({m!r} + '/' + n, 'w').write(n)\n"
        g = '"""synthetic restricted module"""\n' + policy.GATE
        self.modules = {
            "test_a_safe.py": ("import unittest\n" + mark + "class A(unittest.TestCase):\n"
                               "    def test_one(self):\n        mark('a_one')\n"
                               "    def test_two(self):\n        mark('a_two')\n"),
            "test_b_tool.py": (g + "import unittest\n" + mark + "mark('b_imported')\n"
                               "class B(unittest.TestCase):\n    def test_tool(self):\n        mark('b_ran')\n"),
            "test_c_mixed.py": (g + "import unittest\n" + mark + "class C(unittest.TestCase):\n"
                                "    def test_safe(self):\n        mark('c_safe')\n"
                                "    def test_restricted(self):\n        mark('c_restricted')\n"),
            "test_d_unclassified.py": ("import unittest\n" + mark + "mark('d_imported')\n"
                                       "class D(unittest.TestCase):\n    def test_x(self):\n        mark('d_ran')\n"),
            "test_e_stale.py": ("import unittest\n" + mark + "mark('e_imported')\n"
                                "class E(unittest.TestCase):\n    def test_x(self):\n        mark('e_ran')\n"),
            "test_f_env.py": (g + "import os, unittest, json\n" + mark +
                              "class F(unittest.TestCase):\n    def test_env(self):\n"
                              f"        open({m!r} + '/env.json', 'w').write(json.dumps(sorted(k for k in os.environ if k.startswith('QWSE_'))))\n"
                              "@unittest.skipUnless(os.environ.get('QWSE_REAL_TESTS') == '1', 'off')\n"
                              "class G(unittest.TestCase):\n    def test_real(self):\n        mark('g_real')\n"),
            "test_h_heldout.py": (g + "import unittest\n" + mark +
                                  "class H(unittest.TestCase):\n    def test_safe(self):\n        mark('h_safe')\n"
                                  "    def test_heldout(self):\n        mark('h_heldout')\n"),
        }
        for n, s in self.modules.items():
            (self.d / n).write_text(s)
        self.cats = {"test_a_safe.py": ("safe", {"A.test_one": ["safe_synthetic"], "A.test_two": ["safe_synthetic"]}),
                     "test_b_tool.py": ("never", {"B.test_tool": ["external_tool_execution"]}),
                     "test_c_mixed.py": ("safe", {"C.test_safe": ["safe_synthetic"],
                                                  "C.test_restricted": ["real_model_metadata"]}),
                     "test_e_stale.py": ("safe", {"E.test_x": ["safe_synthetic"]}),
                     "test_f_env.py": ("safe", {"F.test_env": ["safe_synthetic"], "G.test_real": ["network_access"]}),
                     "test_h_heldout.py": ("safe", {"H.test_safe": ["safe_synthetic"], "H.test_heldout": ["heldout_access"]}),
                     "test.py": ("safe", {t: ["safe_synthetic"] for t in policy.scan(HERE / "test.py")})}
        self.write_registry()

    def write_registry(self, manifest=True):
        reg = {}
        for n, (imp, tests) in self.cats.items():
            if not (self.d / n).exists():
                continue
            sha = hashlib.sha256((self.d / n).read_bytes()).hexdigest()
            if n == "test_e_stale.py":
                sha = "0" * 64                                   # reviewed at another content
            reg[n] = {"sha256": sha, "import": imp, "notes": "synthetic", "tests": tests,
                      "gate": any(c != ["safe_synthetic"] for c in tests.values())}
        doc = {"meta": {"registry_version": 3, "protocol": 2, "manifest": "../MANIFEST.sha256"}, "modules": reg}
        (self.d / "_test_registry.py").write_text('"""synthetic"""\nREGISTRY = ' + repr(doc) + "\n")
        if manifest:
            self.write_manifest()

    def write_manifest(self):
        names = ["_test_registry.py", "_qwse_test_policy.py"] + [n for n, (_, t) in self.cats.items()
                                                                  if (self.d / n).exists() and any(c != ["safe_synthetic"] for c in t.values())]
        self.manifest.write_text("# synthetic safety manifest\n" + "".join(
            f"{hashlib.sha256((self.d / n).read_bytes()).hexdigest()}  {self.d.name}/{n}\n" for n in names))

    @property
    def manifest(self):
        return self.d.parent / "MANIFEST.sha256"

    def drop_bad(self):
        (self.d / "test_d_unclassified.py").unlink()
        (self.d / "test_e_stale.py").unlink()
        self.write_registry()

    def marked(self):
        return {p.name for p in self.marks.iterdir()}


class FixtureCase(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp(prefix="policy-"))
        self.addCleanup(shutil.rmtree, self.t, True)
        self.env = clean_env(QWSE_REAL_TESTS="1", QWSE_PRIVATE_SUITE_TEST_REASON_DEV="1", QWSE_ANYTHING="x",
                             XDG_STATE_HOME=str(self.t / "state"))

    def assert_never_executed(self, marks):
        for m in ("b_imported", "b_ran", "c_restricted", "d_imported", "d_ran", "e_imported", "e_ran", "g_real",
                  "h_heldout"):
            self.assertNotIn(m, marks)


class Discovery(FixtureCase):
    def test_flat_discovery_is_fail_closed(self):
        fx = Fixture(self.t)
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(fx.d), "-v"], cwd=self.t,
                           env=self.env, capture_output=True, text=True, timeout=120)
        self.assertNotEqual(r.returncode, 0, r.stderr)                          # unclassified and stale refused
        self.assertIn("test_d_unclassified.py refused (unclassified)", r.stderr)
        self.assertIn("test_e_stale.py refused (stale)", r.stderr)
        self.assertIn("test_b_tool.py excluded", r.stderr)
        marks = fx.marked()
        self.assert_never_executed(marks)
        self.assertTrue({"a_one", "a_two", "c_safe", "h_safe"} <= marks, marks)
        self.assertEqual(json.loads((fx.marks / "env.json").read_text()), [])   # inherited QWSE_* removed
        fx.drop_bad()
        for p in fx.marks.iterdir():
            p.unlink()
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(fx.d), "-v"], cwd=self.t,
                           env=self.env, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assert_never_executed(fx.marked())
        self.assertIn("OK (skipped=", r.stderr)

    def test_package_discovery_is_fail_closed(self):
        fx = Fixture(self.t / "pkgroot", package=True)
        r = subprocess.run([sys.executable, "-m", "unittest", "-v"], cwd=self.t / "pkgroot", env=self.env,
                           capture_output=True, text=True, timeout=120)
        self.assertNotEqual(r.returncode, 0, r.stderr)
        self.assertIn("discovery refused before any import", r.stderr)     # protocol 2: nothing is imported
        self.assertEqual(fx.marked(), set())
        fx.drop_bad()
        r = subprocess.run([sys.executable, "-m", "unittest", "-v"], cwd=self.t / "pkgroot", env=self.env,
                           capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        marks = fx.marked()
        self.assert_never_executed(marks)
        self.assertTrue({"a_one", "c_safe"} <= marks, r.stderr[-2000:])
        self.assertEqual(json.loads((fx.marks / "env.json").read_text()), [])

    def test_pattern_cannot_reach_restricted_through_safe_modules(self):
        # a safe module importing an excluded one is skipped with it; the excluded file never runs
        fx = Fixture(self.t)
        fx.drop_bad()
        (fx.d / "test_i_imports.py").write_text("import unittest\nimport test_b_tool\n"
                                                "class I(unittest.TestCase):\n    def test_x(self):\n        pass\n")
        fx.cats["test_i_imports.py"] = ("safe", {"I.test_x": ["safe_synthetic"]})
        fx.write_registry()
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(fx.d)], cwd=self.t,
                           env=self.env, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assert_never_executed(fx.marked())


class DirectInvocation(FixtureCase):
    """Restricted modules refuse every path that bypasses the policy guard, before their own imports."""

    def setUp(self):
        super().setUp()
        self.fx = Fixture(self.t / "root", package=True)
        self.fx.drop_bad()

    def py(self, *a, cwd=None):
        return subprocess.run([sys.executable, *a], cwd=cwd or self.fx.d, env=self.env, capture_output=True, text=True,
                              timeout=120)

    def assert_refused(self, r, marks=()):
        self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("QWSE test policy", r.stdout + r.stderr)
        self.assert_never_executed(self.fx.marked())
        for m in marks:
            self.assertNotIn(m, self.fx.marked())

    def test_unittest_module_selection(self):
        for mod in ("test_b_tool", "test_c_mixed", "test_h_heldout", "test_f_env"):
            r = self.py("-m", "unittest", mod)
            self.assert_refused(r, ("c_safe", "h_safe"))
            self.assertIn("was not loaded by the test policy guard", r.stderr)

    def test_unittest_single_test_selection(self):
        self.assert_refused(self.py("-m", "unittest", "test_c_mixed.C.test_restricted"), ("c_safe",))

    def test_discovery_pattern(self):
        r = self.py("-m", "unittest", "discover", "-s", str(self.fx.d), "-p", "test_[bch]*", cwd=self.t)
        self.assert_refused(r, ("c_safe", "h_safe"))

    def test_plain_import_and_import_from_another_module(self):
        self.assert_refused(self.py("-c", "import test_c_mixed"))
        (self.fx.d / "test_i_imports.py").write_text("import unittest\nimport test_b_tool\n"
                                                     "class I(unittest.TestCase):\n    def test_x(self):\n        pass\n")
        self.fx.cats["test_i_imports.py"] = ("safe", {"I.test_x": ["safe_synthetic"]})
        self.fx.write_registry()
        self.assert_refused(self.py("-m", "unittest", "test_i_imports"))

    def test_script_and_runpy(self):
        self.assert_refused(self.py(str(self.fx.d / "test_c_mixed.py")), ("c_safe",))
        self.assert_refused(self.py("-m", "test_c_mixed"), ("c_safe",))
        r = self.py("-m", "tests.test_c_mixed", cwd=self.fx.d.parent)     # runpy through the package: guard active
        self.assert_refused(r, ("c_safe",))

    def test_package_selection_runs_safe_part_only(self):
        r = self.py("-m", "unittest", "-v", "tests.test_c_mixed", cwd=self.fx.d.parent)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("c_safe", self.fx.marked())
        self.assertIn("excluded (real_model_metadata)", r.stderr)
        r = self.py("-m", "unittest", "-v", "tests.test_b_tool", cwd=self.fx.d.parent)
        self.assertNotEqual(r.returncode, 0)                      # explicit selection of an excluded module: refused
        self.assertIn("test_b_tool.py excluded (external_tool_execution); not imported", r.stderr)
        self.assert_never_executed(self.fx.marked())

    def test_changed_module_refused_even_through_the_guard(self):
        with open(self.fx.d / "test_c_mixed.py", "a") as f:
            f.write("\n# changed after the review\n")
        r = self.py("-m", "unittest", "discover", "-s", str(self.fx.d), cwd=self.t)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("test_c_mixed.py refused (stale)", r.stderr)
        self.assertNotIn("c_safe", self.fx.marked())
        self.assert_refused(self.py("-c", "import test; import test_c_mixed"), ("c_safe",))

    def test_manifest_or_registry_unavailable(self):
        self.fx.manifest.unlink()
        r = self.py("-I", str(self.fx.d / "_qwse_test_policy.py"), "plan")
        self.assertEqual(r.returncode, 3)
        self.assertIn("safety manifest unavailable", r.stdout)
        r = self.py("-m", "unittest", "discover", "-s", str(self.fx.d), cwd=self.t)
        self.assertNotEqual(r.returncode, 0)
        self.assertNotIn("c_safe", self.fx.marked())
        self.fx.write_manifest()
        (self.fx.d / "_test_registry.py").unlink()
        self.assert_refused(self.py("-c", "import test_c_mixed"), ("c_safe",))
        self.assertEqual(self.py("-I", str(self.fx.d / "_qwse_test_policy.py"), "plan").returncode, 1)  # no registry: error


class OfficialPath(FixtureCase):
    """The official runner (python3 -I _qwse_test_policy.py) refuses the residual early-import cases before any
    side effect: an unknown package sorting before test.py and a stray module shadowing a module the runner imports."""

    def setUp(self):
        super().setUp()
        self.fx = Fixture(self.t)
        self.fx.drop_bad()

    def runner(self, *a, isolated=True):
        return subprocess.run([sys.executable, *(["-I"] if isolated else []), str(self.fx.d / "_qwse_test_policy.py"), *a],
                              cwd=self.fx.d, env=self.env, capture_output=True, text=True, timeout=120)

    def write_marker_module(self, rel):
        f = self.fx.d / rel
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"open({str(self.fx.marks)!r} + '/{rel.replace('/', '_')}_imported', 'w').write('x')\n")

    def test_package_sorting_before_test_py_refused_before_import(self):
        self.write_marker_module("aa_pkg/__init__.py")
        for cmd in ("plan", "run"):
            r = self.runner(cmd)
            self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
            self.assertIn("aa_pkg/: unexpected directory or package", r.stdout)
        self.assertEqual(self.fx.marked(), set())                 # prevented, not just detected
        self.assertFalse((self.t / "state").exists())

    def test_shadowing_module_refused_before_import(self):
        for name in ("json.py", "argparse.py", "unittest.py", "hashlib.py"):
            self.write_marker_module(name)
        r = self.runner("run")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("json.py: unexpected file in the tests directory", r.stdout)
        self.assertEqual(self.fx.marked(), set())

    def test_runner_without_safe_path_refuses_before_any_import(self):
        self.write_marker_module("json.py")
        self.write_marker_module("argparse.py")
        r = self.runner("run", isolated=False)                    # someone runs the module directly
        self.assertEqual(r.returncode, 3)
        self.assertIn("REFUSED: run the QWSE test policy through scripts/run_safe_tests.sh", r.stderr)
        self.assertEqual(self.fx.marked(), set())

    def test_clean_tree_runs_safe_only_with_inherited_variables(self):
        r = self.runner("run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assert_never_executed(self.fx.marked())
        self.assertIn("ignored inherited variables: QWSE_ANYTHING, QWSE_PRIVATE_SUITE_TEST_REASON_DEV, QWSE_REAL_TESTS",
                      r.stdout)

    def test_manifest_missing_and_changed_files_refused(self):
        self.fx.manifest.unlink()
        self.assertEqual(self.runner("run").returncode, 3)
        self.fx.write_manifest()
        with open(self.fx.d / "test_a_safe.py", "a") as f:
            f.write("\n")
        self.assertEqual(self.runner("run").returncode, 3)
        self.assertEqual(self.fx.marked(), set())

    def test_no_alternative_discovery_mode(self):
        for a in (["discover"], ["run", "--discover"], ["run", "-p", "test_*"], ["run", "--pattern", "test_b*"]):
            r = self.runner(*a)
            self.assertEqual(r.returncode, 2, (a, r.stderr))          # argparse refusal: only plan and run exist
        self.assertEqual(self.fx.marked(), set())
        src = (HERE / "_qwse_test_policy.py").read_text()
        self.assertNotIn("loader.discover(start_dir=str(HERE)", src)
        main_src = src[src.index("def main("):src.index("def _flatten(")]
        self.assertNotIn("discover", main_src)                       # the runner never uses unittest discovery

    def test_package_discovery_shadowing_module_refused_before_import(self):
        fx = Fixture(self.t / "pkgroot", package=True)
        fx.drop_bad()
        (fx.d / "json.py").write_text(f"open({str(fx.marks)!r} + '/json_imported', 'w').write('x')\n")
        r = subprocess.run([sys.executable, "-m", "unittest", "-v"], cwd=fx.d.parent, env=self.env, capture_output=True,
                           text=True, timeout=120)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("json.py: unexpected file in the tests directory", r.stderr)
        self.assertEqual(fx.marked(), set())

    def test_flat_discovery_shadowing_module_is_detected(self):
        # non-official flat path: the discovery puts this directory first on sys.path before test.py runs, so a stray
        # module shadowing one the policy imports is executed; it is detected and the run fails (documented limit)
        (self.fx.d / "hashlib.py").write_text(f"open({str(self.fx.marks)!r} + '/hashlib_imported', 'w').write('x')\n")
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(self.fx.d)], cwd=self.t, env=self.env,
                           capture_output=True, text=True, timeout=120)
        self.assertNotEqual(r.returncode, 0)
        self.assert_never_executed(self.fx.marked())

    def test_official_wrapper_uses_isolated_python(self):
        sh = (ROOT / "scripts" / "run_safe_tests.sh").read_text()
        self.assertIn('python3 -I "$ROOT/phase4/tests/_qwse_test_policy.py"', sh)
        self.assertIn("-u LD_LIBRARY_PATH -u PYTHONPATH", sh)


class Integrity(FixtureCase):
    def setUp(self):
        super().setUp()
        self.fx = Fixture(self.t)
        self.fx.drop_bad()

    def problems(self):
        return " | ".join(policy.classify(self.fx.d)["problems"])

    def test_clean(self):
        self.assertEqual(self.problems(), "")

    def test_test_added_or_removed_with_matching_sha(self):
        src = (self.fx.d / "test_a_safe.py").read_text()
        (self.fx.d / "test_a_safe.py").write_text(src + "    def test_three(self):\n        pass\n")
        self.fx.write_registry()                                  # sha re-pinned, test list not updated
        self.assertIn("tests differ from the registry (unlisted ['A.test_three']", self.problems())
        (self.fx.d / "test_a_safe.py").write_text(src.replace("    def test_two(self):\n        mark('a_two')\n", ""))
        self.fx.write_registry()
        self.assertIn("missing ['A.test_two']", self.problems())

    def test_module_replaced_or_modified(self):
        (self.fx.d / "test_c_mixed.py").write_text((self.fx.d / "test_a_safe.py").read_text())
        self.assertIn("test_c_mixed.py: changed since its classification", self.problems())

    def test_category_or_registry_changed_after_freeze(self):
        self.fx.cats["test_c_mixed.py"] = ("safe", {"C.test_safe": ["safe_synthetic"], "C.test_restricted": ["inference"]})
        self.fx.write_registry(manifest=False)                    # registry edited, manifest not re-frozen
        self.assertIn("_test_registry.py: not in the safety manifest or changed since the freeze", self.problems())

    def test_gate_removed_or_moved(self):
        src = (self.fx.d / "test_c_mixed.py").read_text()
        moved = src.replace(policy.GATE, "").replace("import unittest\n", "import unittest\n" + policy.GATE, 1)
        (self.fx.d / "test_c_mixed.py").write_text(moved)
        self.fx.write_registry()
        self.assertIn("test_c_mixed.py: restricted tests but the in-module gate is not its first code", self.problems())

    def test_unfrozen_gated_module(self):
        with open(self.fx.d / "test_c_mixed.py", "a") as f:
            f.write("\n")
        self.fx.write_registry(manifest=False)
        self.fx.write_manifest()
        self.fx.manifest.write_text("\n".join(l for l in self.fx.manifest.read_text().splitlines()
                                                           if not l.endswith("test_c_mixed.py")) + "\n")
        self.assertIn("test_c_mixed.py: not frozen in the safety manifest", self.problems())


class Packages(FixtureCase):
    def pkg(self, fx, name, init=True, nested=False):
        d = fx.d / name
        d.mkdir()
        body = f"open({str(fx.marks)!r} + '/{name}_imported', 'w').write('x')\n"
        if init:
            (d / "__init__.py").write_text(body)
        else:
            (d / "test_ns.py").write_text(body + "import unittest\nclass N(unittest.TestCase):\n    def test_n(self):\n        pass\n")
        if nested:
            (d / "inner").mkdir()
            (d / "inner" / "__init__.py").write_text(f"open({str(fx.marks)!r} + '/inner_imported', 'w').write('x')\n")
        return d

    def test_unknown_package_package_discovery_refused_before_import(self):
        fx = Fixture(self.t / "root", package=True)
        fx.drop_bad()
        self.pkg(fx, "aa_pkg", nested=True)
        r = subprocess.run([sys.executable, "-m", "unittest", "-v"], cwd=fx.d.parent, env=self.env, capture_output=True,
                           text=True, timeout=120)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("discovery refused before any import", r.stderr)
        self.assertEqual(fx.marked(), set())                      # neither the package nor any test ran

    def test_unknown_package_flat_discovery_after_the_guard(self):
        fx = Fixture(self.t)
        fx.drop_bad()
        self.pkg(fx, "zz_pkg", nested=True)
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(fx.d)], cwd=self.t, env=self.env,
                           capture_output=True, text=True, timeout=120)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("package zz_pkg inside the tests tree is not registered", r.stderr)
        self.assertNotIn("zz_pkg_imported", fx.marked())
        self.assertNotIn("inner_imported", fx.marked())

    def test_unknown_package_flat_discovery_before_the_guard_is_detected(self):
        # documented limit: flat discovery imports 'aa_pkg' (sorts before test.py) before any project code runs
        fx = Fixture(self.t)
        fx.drop_bad()
        self.pkg(fx, "aa_pkg")
        r = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(fx.d), "-v"], cwd=self.t,
                           env=self.env, capture_output=True, text=True, timeout=120)
        self.assertIn("aa_pkg_imported", fx.marked())             # the gap, shown rather than hidden
        self.assertNotEqual(r.returncode, 0)                      # ... and the run fails
        self.assertIn("package code from the tests tree ran before the guard", r.stderr)
        self.assert_never_executed(fx.marked())                   # restricted tests still never ran

    def test_namespace_package_refused(self):
        fx = Fixture(self.t)
        fx.drop_bad()
        self.pkg(fx, "zz_ns", init=False)
        r = subprocess.run([sys.executable, "-c", "import test; import zz_ns.test_ns"], cwd=fx.d, env=self.env,
                           capture_output=True, text=True, timeout=120)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("inside the tests tree is not registered", r.stderr)
        self.assertNotIn("zz_ns_imported", fx.marked())
        r = subprocess.run([sys.executable, "-I", str(fx.d / "_qwse_test_policy.py"), "plan"], cwd=fx.d, env=self.env,
                           capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 3)
        self.assertIn("zz_ns/: unexpected directory or package", r.stdout)

    def test_pytest_hook_ignores_everything_with_an_unknown_package(self):
        fx = Fixture(self.t)
        fx.drop_bad()
        self.pkg(fx, "zz_pkg")
        self.assertTrue(policy.pytest_ignore(fx.d / "test_a_safe.py", self.t, fx.d))
        self.assertTrue(policy.pytest_ignore(fx.d / "zz_pkg", self.t, fx.d))


class Runner(FixtureCase):
    def run_policy(self, fx, *a):
        return subprocess.run([sys.executable, "-I", str(fx.d / "_qwse_test_policy.py"), *a], cwd=fx.d, env=self.env,
                              capture_output=True, text=True, timeout=120)

    def test_plan_refuses_unclassified_then_runs_safe_only(self):
        fx = Fixture(self.t)
        r = self.run_policy(fx, "plan")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("PROBLEM test_d_unclassified.py: unclassified", r.stdout)
        r = self.run_policy(fx, "run")
        self.assertEqual(r.returncode, 3)
        self.assertEqual(fx.marked(), set())                                    # nothing imported, nothing run
        fx.drop_bad()
        r = self.run_policy(fx, "plan")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("selected 8 tests; excluded 4", r.stdout)
        self.assertIn("ignored inherited variables: QWSE_ANYTHING, QWSE_PRIVATE_SUITE_TEST_REASON_DEV, QWSE_REAL_TESTS",
                      r.stdout)
        r = self.run_policy(fx, "run")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assert_never_executed(fx.marked())
        rec = next((self.t / "state/qwse/test-runs").iterdir())
        res = json.loads((rec / "result.json").read_text())
        self.assertEqual((res["exit"], res["run"], res["skipped"], res["excluded"]), (0, 8, 0, 4))
        sel = json.loads((rec / "selection.json").read_text())
        self.assertNotIn("test_c_mixed.C.test_restricted", sel["selected"])
        self.assertEqual(sel["excluded"]["test_h_heldout.H.test_heldout"], ["heldout_access"])
        self.assertEqual(oct(rec.stat().st_mode & 0o777), "0o700")

    def test_opt_in_refusals_and_precheck(self):
        fx = Fixture(self.t)
        fx.drop_bad()
        r = self.run_policy(fx, "run", "--allow", "heldout_access", "--authorisation", "x" * 40, "--confirm", "0")
        self.assertEqual(r.returncode, 3)
        self.assertIn("heldout_access can never be enabled", r.stderr)
        r = self.run_policy(fx, "run", "--allow", "external_tool_execution")
        self.assertEqual(r.returncode, 3)
        self.assertIn("needs --authorisation", r.stderr)
        r = self.run_policy(fx, "run", "--allow", "external_tool_execution", "--authorisation", "synthetic " * 4)
        self.assertEqual(r.returncode, 4)                                       # pre-check: prints the hash only
        self.assertIn("repeat with --confirm", r.stderr)
        self.assertEqual(fx.marked(), set())
        self.assertFalse((self.t / "state").exists())

    def test_plan_hash_changes_with_allow_and_heldout_never_selected(self):
        fx = Fixture(self.t)
        fx.drop_bad()
        base = policy.plan(fx.d)
        every = policy.plan(fx.d, allow=set(policy.RESTRICTED))
        self.assertNotEqual(base["selection_sha256"], every["selection_sha256"])
        self.assertIn("test_h_heldout.H.test_heldout", every["excluded"])
        self.assertIn("test_b_tool.B.test_tool", every["excluded"])            # import 'never' stays excluded
        self.assertIn("test_c_mixed.C.test_restricted", every["selected"])     # only with an explicit category
        with self.assertRaises(policy.PolicyError):
            policy.plan(fx.d, allow={"heldout_access"})
        with self.assertRaises(policy.PolicyError):
            policy.plan(fx.d, allow={"everything"})


class Registry(unittest.TestCase):
    def test_real_directory_fully_classified(self):
        c = policy.classify(HERE)
        self.assertEqual(c["problems"], [])
        files = sorted(p.name for p in HERE.iterdir() if policy.is_test_file(p.name) and p.name not in policy.INFRA)
        self.assertEqual(sorted(c["modules"]), files)
        for name, m in c["modules"].items():
            self.assertEqual(m["status"], "ok", name)
            self.assertEqual(set(m["tests"]), set(policy.scan(HERE / name)), name)

    def test_real_default_selection(self):
        p = policy.plan(HERE)
        self.assertEqual(p["problems"], [])
        self.assertEqual(p["excluded"], EXPECTED_RESTRICTED)
        self.assertFalse(any(k.startswith("test_moe_capture.") for k in p["selected"]))
        self.assertEqual(policy.load_registry()["modules"]["test_moe_capture.py"]["import"], "never")
        every = policy.plan(HERE, allow=set(policy.RESTRICTED))
        for k, cats in EXPECTED_RESTRICTED.items():
            self.assertEqual(k in every["excluded"], "heldout_access" in cats or k.startswith("test_moe_capture."), k)

    def test_registry_is_a_pure_literal(self):
        bad = Path(tempfile.mkdtemp(prefix="reg-"))
        self.addCleanup(shutil.rmtree, bad, True)
        (bad / "_test_registry.py").write_text("import os\nREGISTRY = {}\n")
        with self.assertRaises(policy.PolicyError):
            policy.load_registry(bad / "_test_registry.py")
        meta = '{"registry_version": 3, "protocol": 2, "manifest": "M"}'
        for entry in ('{"sha256": "' + "0" * 64 + '", "import": "safe", "notes": "", "gate": True, '
                      '"tests": {"A.test_x": ["safe_synthetic", "inference"]}}',                        # mixed safe
                      '{"sha256": "' + "0" * 64 + '", "import": "safe", "notes": "", "gate": True, '
                      '"tests": {"A.test_x": ["gpu"]}}',                                                 # unknown category
                      '{"sha256": "' + "0" * 64 + '", "import": "safe", "notes": "", "gate": False, '
                      '"tests": {"A.test_x": ["inference"]}}'):                                         # restricted, ungated
            (bad / "_test_registry.py").write_text('REGISTRY = {"meta": ' + meta + ', "modules": {"test_x.py": ' + entry + '}}\n')
            with self.assertRaises(policy.PolicyError):
                policy.load_registry(bad / "_test_registry.py")
        (bad / "_test_registry.py").write_text('REGISTRY = {"meta": {"registry_version": 1, "protocol": 2, "manifest": "M"}, "modules": {}}\n')
        with self.assertRaises(policy.PolicyError):
            policy.load_registry(bad / "_test_registry.py")

    def test_sanitize_env(self):
        env = {"QWSE_REAL_TESTS": "1", "QWSE_PRIVATE_SUITE_TEST_REASON_DEV": "1", "HOME": "/h"}
        self.assertEqual(policy.sanitize_env(env), ["QWSE_PRIVATE_SUITE_TEST_REASON_DEV", "QWSE_REAL_TESTS"])
        self.assertEqual(env, {"HOME": "/h"})


class PytestHooks(unittest.TestCase):
    """pytest is not installed (no installation authorised): the hooks are called directly with stand-ins."""

    def load_conftest(self, path):
        fake = types.ModuleType("pytest")

        class Exit(Exception):
            pass

        class UsageError(Exception):
            pass

        def exit_(msg, returncode=None):
            raise Exit(msg, returncode)
        fake.exit, fake.Exit, fake.UsageError = exit_, Exit, UsageError
        old = sys.modules.get("pytest")
        sys.modules["pytest"] = fake
        self.addCleanup(lambda: sys.modules.__setitem__("pytest", old) if old else sys.modules.pop("pytest", None))
        spec = importlib.util.spec_from_file_location(f"conftest_{abs(hash(str(path)))}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod, fake

    def test_ignore_collect_root_and_directory(self):
        for cpath in [c for c in (ROOT / "conftest.py", HERE / "conftest.py") if c.exists()]:   # root: private tree only
            c, _ = self.load_conftest(cpath)
            ign = lambda p: c.pytest_ignore_collect(p, None)               # noqa: E731
            for p in (ROOT / "tools", ROOT / "tools/llama.cpp/gguf-py/tests/test_quants.py", ROOT / "results",
                      ROOT / "models", ROOT / "benchmarks", ROOT / "phase4/qwse_p4", HERE / "test_moe_capture.py",
                      HERE / "_qwse_test_policy.py", HERE / "conftest.py", ROOT / "scripts"):
                self.assertTrue(ign(p), (cpath, p))
            for p in (ROOT, ROOT / "phase4", HERE, HERE / "test_core.py", HERE / "test_reason_dev.py", HERE / "test.py"):
                self.assertIsNone(ign(p), (cpath, p))

    def test_modifyitems_deselects_and_refuses(self):
        c, fake = self.load_conftest(ROOT / "conftest.py" if (ROOT / "conftest.py").exists() else HERE / "conftest.py")
        some_safe = next(t for t in policy.load_registry()["modules"]["test_core.py"]["tests"])
        Item = type("Item", (), {"__init__": lambda s, n: setattr(s, "nodeid", n)})
        items = [Item("phase4/tests/test_core.py::" + some_safe.replace(".", "::")),
                 Item("phase4/tests/test_reason_dev.py::TestReasonDev::test_tokens_and_repetition"),
                 Item("phase4/tests/test_stream.py::TestStreamReal::test_real_prune_and_expert_merge")]
        deselected = []
        cfg = types.SimpleNamespace(hook=types.SimpleNamespace(pytest_deselected=lambda items: deselected.extend(items)))
        c.pytest_collection_modifyitems(None, cfg, items)
        self.assertEqual([i.nodeid for i in items], ["phase4/tests/test_core.py::" + some_safe.replace(".", "::")])
        self.assertEqual(len(deselected), 2)
        with self.assertRaises(fake.UsageError):
            c.pytest_collection_modifyitems(None, cfg, [Item("phase4/tests/test_core.py::TestIO::test_not_registered")])
        c.pytest_sessionstart(None)                                         # real directory: no problem

    @unittest.skipUnless((ROOT / "pytest.ini").exists(), "pytest.ini is not exported to the public tree")
    def test_pytest_ini_pins_rootdir_and_paths(self):
        ini = (ROOT / "pytest.ini").read_text()
        self.assertIn("testpaths = phase4/tests", ini)
        for d in ("tools", "models", "results", "benchmarks"):
            self.assertIn(f" {d} ", ini.split("norecursedirs =")[1].split("\n")[0] + " ")


if __name__ == "__main__":
    unittest.main()
