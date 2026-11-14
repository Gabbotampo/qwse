"""agent-dev-v1: 4 DEV repositories in the agent-v1 format, for Phase 4 variant selection only.
Written 2026-11-14 by the AI assistant (Claude, Anthropic) for this project. Never part of a held-out claim, never
used to build calibration data (the tools / repo_multifile calibration corpora use separate calibration-only
repositories). Disjoint in topic from the 12 held-out agent-v1 tasks."""
from textwrap import dedent as d

TASKS = []

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "dev_py_inventory_holds", "category": "multi-file bug",
    "issue": "Stock availability is wrong: committed reservations keep reducing the available quantity, holds on "
             "one product affect others, and expired holds can still be released or committed. The test suite "
             "(`python -m unittest -q`) fails. Fix the library so that it follows the README.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "README.md": d("""\
            # stock

            In-memory inventory with time-limited reservations ("holds"). Time comes from an injected clock.

            - `receive(sku, qty)` adds stock on hand.
            - `available(sku)` = on hand minus the quantity of the **active holds for that sku**.
            - `reserve(sku, qty, ttl)` creates a hold that is active while `now < created + ttl` (a hold whose
              expiry time has been reached is expired). Reserving more than is available raises `ValueError`.
            - `release(hold_id)` cancels an active hold. `commit(hold_id)` turns an active hold into a sale:
              the quantity leaves stock on hand and the hold disappears.
            - Releasing or committing an unknown, already used or expired hold raises `KeyError`.
            """),
        "stock/__init__.py": "from .clock import FakeClock\nfrom .inventory import Inventory\n",
        "stock/clock.py": d('''\
            class FakeClock:
                """Manual clock for tests and simulations."""

                def __init__(self, start=0.0):
                    self.t = start

                def now(self):
                    return self.t

                def advance(self, seconds):
                    self.t += seconds
            '''),
        "stock/holds.py": d('''\
            import itertools


            class HoldBook:
                """Holds keyed by id: (sku, qty, expires_at)."""

                def __init__(self):
                    self._holds = {}
                    self._ids = itertools.count(1)

                def add(self, sku, qty, expires_at):
                    hid = next(self._ids)
                    self._holds[hid] = (sku, qty, expires_at)
                    return hid

                def active(self, now):
                    return [(hid, h) for hid, h in self._holds.items() if h[2] >= now]

                def get(self, hid, now):
                    return self._holds[hid]

                def remove(self, hid):
                    del self._holds[hid]
            '''),
        "stock/inventory.py": d('''\
            from .holds import HoldBook


            class Inventory:
                def __init__(self, clock):
                    self.clock = clock
                    self.on_hand = {}
                    self.holds = HoldBook()

                def receive(self, sku, qty):
                    if qty <= 0:
                        raise ValueError("quantity must be positive")
                    self.on_hand[sku] = self.on_hand.get(sku, 0) + qty

                def available(self, sku):
                    held = sum(qty for _, (s, qty, _) in self.holds.active(self.clock.now()))
                    return self.on_hand.get(sku, 0) - held

                def reserve(self, sku, qty, ttl):
                    if qty <= 0:
                        raise ValueError("quantity must be positive")
                    if qty > self.available(sku):
                        raise ValueError(f"not enough {sku}")
                    return self.holds.add(sku, qty, self.clock.now() + ttl)

                def release(self, hold_id):
                    self.holds.get(hold_id, self.clock.now())
                    self.holds.remove(hold_id)

                def commit(self, hold_id):
                    sku, qty, _ = self.holds.get(hold_id, self.clock.now())
                    self.on_hand[sku] -= qty
            '''),
        "tests/__init__.py": "",
        "tests/test_inventory.py": d('''\
            import unittest

            from stock import FakeClock, Inventory


            class InventoryTest(unittest.TestCase):
                def test_reserve_and_commit(self):
                    inv = Inventory(FakeClock())
                    inv.receive("apple", 10)
                    h = inv.reserve("apple", 3, ttl=60)
                    self.assertEqual(inv.available("apple"), 7)
                    inv.commit(h)
                    self.assertEqual(inv.on_hand["apple"], 7)
                    self.assertEqual(inv.available("apple"), 7)


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_inventory.py": d('''\
            import unittest

            from stock import FakeClock, Inventory


            class HiddenInventory(unittest.TestCase):
                def setUp(self):
                    self.clock = FakeClock()
                    self.inv = Inventory(self.clock)
                    self.inv.receive("apple", 10)
                    self.inv.receive("pear", 5)

                def test_skus_independent(self):
                    self.inv.reserve("apple", 4, ttl=10)
                    self.assertEqual(self.inv.available("pear"), 5)
                    self.assertEqual(self.inv.available("apple"), 6)
                    self.inv.reserve("pear", 5, ttl=10)
                    self.assertEqual(self.inv.available("pear"), 0)

                def test_expiry_boundary(self):
                    h = self.inv.reserve("apple", 4, ttl=10)
                    self.clock.advance(9.5)
                    self.assertEqual(self.inv.available("apple"), 6)
                    self.clock.advance(0.5)
                    self.assertEqual(self.inv.available("apple"), 10)
                    with self.assertRaises(KeyError):
                        self.inv.release(h)
                    with self.assertRaises(KeyError):
                        self.inv.commit(h)
                    self.assertEqual(self.inv.on_hand["apple"], 10)

                def test_release(self):
                    h = self.inv.reserve("apple", 10, ttl=5)
                    with self.assertRaises(ValueError):
                        self.inv.reserve("apple", 1, ttl=5)
                    self.inv.release(h)
                    self.assertEqual(self.inv.available("apple"), 10)
                    with self.assertRaises(KeyError):
                        self.inv.release(h)

                def test_commit_twice(self):
                    h = self.inv.reserve("pear", 2, ttl=5)
                    self.inv.commit(h)
                    with self.assertRaises(KeyError):
                        self.inv.commit(h)
                    self.assertEqual(self.inv.on_hand["pear"], 3)
                    self.assertEqual(self.inv.available("pear"), 3)
            '''),
    },
    "solution": {
        "stock/holds.py@patch": [
            ("if h[2] >= now]", "if h[2] > now]"),
            ("        return self._holds[hid]\n",
             "        h = self._holds[hid]\n        if h[2] <= now:\n            raise KeyError(hid)\n        return h\n"),
        ],
        "stock/inventory.py@patch": [
            ("self.holds.active(self.clock.now()))", "self.holds.active(self.clock.now()) if s == sku)"),
            ("        self.on_hand[sku] -= qty\n", "        self.on_hand[sku] -= qty\n        self.holds.remove(hold_id)\n"),
        ],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "dev_py_report_markdown", "category": "feature",
    "issue": "Add a Markdown output format to the report tool: `report data.json --columns a,b --format markdown` "
             "must print a Markdown table exactly as specified in the README. The text format must not change. "
             "Run the tests with `python -m unittest -q`.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "README.md": d("""\
            # report

            Prints a JSON list of objects as a table: `python -m report.cli data.json --columns name,qty`.

            ## Formats

            `--format text` (default): columns padded with two spaces, trailing spaces removed.

            `--format markdown` (planned):
            - first line `| col1 | col2 |`: the column names joined with ` | `, wrapped in `| ` and ` |`;
            - second line: the same shape with `---` for a text column and `---:` for a numeric column. A column is
              numeric when it has at least one non-missing value and every non-missing value is an int or a float
              (booleans are not numbers);
            - then one line per object, same shape; a missing key or `null` is an empty cell;
            - inside a cell, `|` is written as `\\|` and a newline as a single space.
            """),
        "report/__init__.py": "",
        "report/data.py": d('''\
            import json


            def load_rows(path):
                with open(path, encoding="utf-8") as fh:
                    rows = json.load(fh)
                if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
                    raise ValueError("expected a JSON list of objects")
                return rows


            def cell(value):
                return "" if value is None else str(value)
            '''),
        "report/render.py": d('''\
            from .data import cell


            def render_text(rows, columns):
                widths = {c: max([len(c)] + [len(cell(r.get(c))) for r in rows]) for c in columns}
                lines = ["  ".join(c.ljust(widths[c]) for c in columns).rstrip()]
                for r in rows:
                    lines.append("  ".join(cell(r.get(c)).ljust(widths[c]) for c in columns).rstrip())
                return "\\n".join(lines)
            '''),
        "report/cli.py": d('''\
            import argparse

            from .data import load_rows
            from .render import render_text

            RENDERERS = {"text": render_text}


            def main(argv=None):
                ap = argparse.ArgumentParser(prog="report")
                ap.add_argument("path")
                ap.add_argument("--columns", required=True, help="comma-separated column names")
                ap.add_argument("--format", default="text", choices=sorted(RENDERERS))
                a = ap.parse_args(argv)
                rows = load_rows(a.path)
                print(RENDERERS[a.format](rows, a.columns.split(",")))
                return 0


            if __name__ == "__main__":
                raise SystemExit(main())
            '''),
        "tests/__init__.py": "",
        "tests/test_text.py": d('''\
            import unittest

            from report.render import render_text


            class TextTest(unittest.TestCase):
                def test_text(self):
                    rows = [{"name": "apple", "qty": 3}, {"name": "kiwi"}]
                    self.assertEqual(render_text(rows, ["name", "qty"]), "name   qty\\napple  3\\nkiwi")


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_markdown.py": d(r'''
            import contextlib
            import io
            import json
            import os
            import tempfile
            import unittest

            from report import cli
            from report.render import render_text

            ROWS = [{"name": "apple", "qty": 3, "note": "a|b"}, {"name": "pear", "qty": 10.5, "note": None},
                    {"name": "fig", "note": "x\ny"}]
            EXPECTED = ("| name | qty | note |\n| --- | ---: | --- |\n| apple | 3 | a\\|b |\n| pear | 10.5 |  |\n"
                        "| fig |  | x y |")


            def run(argv):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    cli.main(argv)
                return buf.getvalue().rstrip("\n")


            class HiddenMarkdown(unittest.TestCase):
                def setUp(self):
                    fd, self.path = tempfile.mkstemp(suffix=".json")
                    with os.fdopen(fd, "w") as fh:
                        json.dump(ROWS, fh)

                def tearDown(self):
                    os.unlink(self.path)

                def test_markdown_cli(self):
                    self.assertEqual(run([self.path, "--columns", "name,qty,note", "--format", "markdown"]), EXPECTED)

                def test_bool_and_empty_columns_are_text(self):
                    rows = [{"ok": True, "n": None}, {"ok": False}]
                    with open(self.path, "w") as fh:
                        json.dump(rows, fh)
                    self.assertEqual(run([self.path, "--columns", "ok,n", "--format", "markdown"]),
                                     "| ok | n |\n| --- | --- |\n| True |  |\n| False |  |")

                def test_text_unchanged(self):
                    self.assertEqual(run([self.path, "--columns", "name,qty"]), render_text(ROWS, ["name", "qty"]))
            ''').lstrip(),
    },
    "solution": {
        "report/render.py@patch": [
            ("from .data import cell\n", "from .data import cell\n\n\ndef _md(value):\n"
             "    return cell(value).replace(\"|\", \"\\\\|\").replace(\"\\n\", \" \")\n\n\n"
             "def _numeric(rows, c):\n    vals = [r[c] for r in rows if r.get(c) is not None]\n"
             "    return bool(vals) and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals)\n\n\n"
             "def render_markdown(rows, columns):\n"
             "    lines = [\"| \" + \" | \".join(columns) + \" |\",\n"
             "             \"| \" + \" | \".join(\"---:\" if _numeric(rows, c) else \"---\" for c in columns) + \" |\"]\n"
             "    for r in rows:\n        lines.append(\"| \" + \" | \".join(_md(r.get(c)) for c in columns) + \" |\")\n"
             "    return \"\\n\".join(lines)\n"),
        ],
        "report/cli.py@patch": [
            ("from .render import render_text\n", "from .render import render_markdown, render_text\n"),
            ('RENDERERS = {"text": render_text}', 'RENDERERS = {"text": render_text, "markdown": render_markdown}'),
        ],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "dev_js_router_params", "category": "multi-file bug",
    "issue": "The tiny HTTP router does not follow its README: encoded parameters are not decoded, query strings "
             "and trailing slashes break matching, dots in route literals match any character and a wrong method "
             "gives 404 instead of 405. Fix it. The tests run with `node test/router.test.cjs`.",
    "test_cmd": "node test/router.test.cjs",
    "grade_cmd": "node test/router.test.cjs && node test/hidden.test.cjs",
    "repo": {
        "README.md": d("""\
            # router

            `new Router().add(method, pattern, handler)`; `handle(method, url)` returns the handler's result.

            - Patterns contain literal text and `:name` parameters; a parameter matches one non-empty path segment.
              Literal text matches exactly (characters such as `.` have no special meaning).
            - Parameter values are URL-decoded (`%20` becomes a space; an encoded `/` stays inside the value).
            - The query string (from `?`) is ignored, and a single trailing slash is optional.
            - Methods are case-insensitive. The first matching route wins.
            - No route matches the path: `{ status: 404 }`. A route matches the path but not the method:
              `{ status: 405 }`.
            """),
        "src/match.js": d('''\
            // Compile a route pattern such as "/users/:id/posts/:postId" into a matcher.
            function compile(pattern) {
              const names = [];
              const re = pattern.replace(/:(\\w+)/g, (_, name) => { names.push(name); return '([^/]+)'; });
              const rx = new RegExp('^' + re + '$');
              return (path) => {
                const m = rx.exec(path);
                if (!m) return null;
                const params = {};
                names.forEach((n, i) => { params[n] = m[i + 1]; });
                return params;
              };
            }
            module.exports = { compile };
            '''),
        "src/router.js": d('''\
            const { compile } = require('./match');

            class Router {
              constructor() { this.routes = []; }

              add(method, pattern, handler) {
                this.routes.push({ method, match: compile(pattern), handler });
                return this;
              }

              handle(method, url) {
                for (const r of this.routes) {
                  const params = r.match(url);
                  if (params && r.method === method) return r.handler(params);
                }
                return { status: 404 };
              }
            }
            module.exports = { Router };
            '''),
        "test/router.test.cjs": d('''\
            const assert = require('node:assert/strict');
            const { Router } = require('../src/router');
            const r = new Router().add('GET', '/users/:id', (p) => ({ status: 200, body: 'user ' + p.id }));
            assert.deepEqual(r.handle('GET', '/users/42'), { status: 200, body: 'user 42' });
            assert.deepEqual(r.handle('GET', '/users/a%20b'), { status: 200, body: 'user a b' });
            assert.deepEqual(r.handle('GET', '/nothing'), { status: 404 });
            console.log('OK');
            '''),
    },
    "hidden": {
        "test/hidden.test.cjs": d('''\
            const assert = require('node:assert/strict');
            const { Router } = require('../src/router');
            const r = new Router()
              .add('GET', '/users/:id', (p) => ({ status: 200, body: 'user ' + p.id }))
              .add('POST', '/users/:id', (p) => ({ status: 201, body: 'saved ' + p.id }))
              .add('GET', '/files/v1.0/:name', (p) => ({ status: 200, body: p.name }))
              .add('get', '/a/:x/b/:y', (p) => ({ status: 200, body: p.x + ',' + p.y }));
            assert.deepEqual(r.handle('get', '/users/7'), { status: 200, body: 'user 7' });
            assert.deepEqual(r.handle('GET', '/users/7/'), { status: 200, body: 'user 7' });
            assert.deepEqual(r.handle('GET', '/users/7?tab=posts'), { status: 200, body: 'user 7' });
            assert.deepEqual(r.handle('POST', '/users/%E5%BC%A0%20san'), { status: 201, body: 'saved \\u5f20 san' });
            assert.deepEqual(r.handle('DELETE', '/users/7'), { status: 405 });
            assert.deepEqual(r.handle('GET', '/files/v1x0/readme'), { status: 404 });
            assert.deepEqual(r.handle('GET', '/files/v1.0/read%2Fme'), { status: 200, body: 'read/me' });
            assert.deepEqual(r.handle('GET', '/a/1/b/2'), { status: 200, body: '1,2' });
            assert.deepEqual(r.handle('GET', '/users//'), { status: 404 });
            assert.deepEqual(r.handle('GET', '/users/7//'), { status: 404 });
            console.log('OK');
            '''),
    },
    "solution": {
        "src/match.js": d(r'''
            // Compile a route pattern such as "/users/:id/posts/:postId" into a matcher.
            const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

            function compile(pattern) {
              const names = [];
              const re = pattern.split(/(:\w+)/).map((part) => {
                if (part.startsWith(':')) { names.push(part.slice(1)); return '([^/]+)'; }
                return esc(part);
              }).join('');
              const rx = new RegExp('^' + re + '$');
              return (path) => {
                const m = rx.exec(path);
                if (!m) return null;
                const params = {};
                names.forEach((n, i) => { params[n] = decodeURIComponent(m[i + 1]); });
                return params;
              };
            }
            module.exports = { compile };
            ''').lstrip(),
        "src/router.js@patch": [
            ("""    for (const r of this.routes) {
      const params = r.match(url);
      if (params && r.method === method) return r.handler(params);
    }
    return { status: 404 };""",
             """    let path = url.split('?')[0];
    if (path.length > 1 && path.endsWith('/')) path = path.slice(0, -1);
    let seen = false;
    for (const r of this.routes) {
      const params = r.match(path);
      if (!params) continue;
      seen = true;
      if (r.method.toUpperCase() === method.toUpperCase()) return r.handler(params);
    }
    return { status: seen ? 405 : 404 };"""),
        ],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "dev_py_units_imperial", "category": "coordinated change",
    "issue": "Add the imperial length units to the `units` package: inch (`in`, 0.0254 m), foot (`ft`, 0.3048 m), "
             "yard (`yd`, 0.9144 m) and mile (`mi`, 1609.344 m), with the aliases inch/inches, foot/feet, "
             "yard/yards and mile/miles (case-insensitive like the existing ones). `parse` must also accept compound "
             "lengths such as `5 ft 3 in` or `1 km 20 m`: a sequence of non-negative parts, each a number followed by "
             "a unit, with optional spaces; a single leading `-` negates the whole length. Update the README. "
             "Run the tests with `python -m unittest -q`.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "README.md": d("""\
            # units

            Length parsing and conversion. `parse("3.5 km")` returns metres; `convert("250 cm", "m")` converts;
            `describe("1500 m", "km")` formats with 4 significant digits.

            | unit | metres | aliases |
            |---|---:|---|
            | m | 1 | meter, meters, metre, metres |
            | km | 1000 | kilometer, kilometers |
            | cm | 0.01 | centimeter, centimeters |
            | mm | 0.001 | millimeter, millimeters |
            """),
        "units/__init__.py": "",
        "units/table.py": d('''\
            """Length units: factor to metres, and accepted aliases."""
            FACTORS = {"m": 1.0, "km": 1000.0, "cm": 0.01, "mm": 0.001}
            ALIASES = {"meter": "m", "meters": "m", "metre": "m", "metres": "m", "kilometer": "km", "kilometers": "km",
                       "centimeter": "cm", "centimeters": "cm", "millimeter": "mm", "millimeters": "mm"}


            def resolve(name):
                key = name.strip().lower()
                key = ALIASES.get(key, key)
                if key not in FACTORS:
                    raise ValueError(f"unknown unit {name!r}")
                return key
            '''),
        "units/parse.py": d('''\
            import re

            from .table import FACTORS, resolve

            QUANTITY = re.compile(r"^\\s*(-?\\d+(?:\\.\\d+)?)\\s*([A-Za-z]+)\\s*$")


            def parse(text):
                """Parse a length such as '3.5 km' and return it in metres."""
                m = QUANTITY.match(text)
                if not m:
                    raise ValueError(f"cannot parse {text!r}")
                value, unit = m.groups()
                return float(value) * FACTORS[resolve(unit)]
            '''),
        "units/convert.py": d('''\
            from .parse import parse
            from .table import FACTORS, resolve


            def convert(text, to):
                return parse(text) / FACTORS[resolve(to)]


            def describe(text, to):
                unit = resolve(to)
                return f"{convert(text, unit):.4g} {unit}"
            '''),
        "tests/__init__.py": "",
        "tests/test_units.py": d('''\
            import unittest

            from units.convert import convert, describe
            from units.parse import parse


            class UnitsTest(unittest.TestCase):
                def test_metric(self):
                    self.assertAlmostEqual(parse("3.5 km"), 3500)
                    self.assertAlmostEqual(parse("12 mm"), 0.012)
                    self.assertAlmostEqual(convert("250 cm", "m"), 2.5)
                    self.assertEqual(describe("1500 m", "kilometers"), "1.5 km")

                def test_unknown(self):
                    with self.assertRaises(ValueError):
                        parse("3 parsecs")


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_units.py": d('''\
            import unittest

            from units.convert import convert, describe
            from units.parse import parse


            class HiddenUnits(unittest.TestCase):
                def test_imperial(self):
                    self.assertAlmostEqual(parse("1 in"), 0.0254)
                    self.assertAlmostEqual(parse("2 ft"), 0.6096)
                    self.assertAlmostEqual(parse("3 yd"), 2.7432)
                    self.assertAlmostEqual(parse("1 mi"), 1609.344)
                    self.assertAlmostEqual(convert("1 mi", "ft"), 5280)

                def test_aliases(self):
                    for text in ["1 foot", "1 feet", "1 FT", "12 inches", "12 inch", "1 Foot"]:
                        self.assertAlmostEqual(parse(text), 0.3048, msg=text)
                    self.assertAlmostEqual(parse("2 yards"), 1.8288)
                    self.assertAlmostEqual(parse("1 miles"), 1609.344)

                def test_compound(self):
                    self.assertAlmostEqual(parse("5 ft 3 in"), 1.6002)
                    self.assertAlmostEqual(parse("5ft3in"), 1.6002)
                    self.assertAlmostEqual(parse("-5 ft 3 in"), -1.6002)
                    self.assertAlmostEqual(parse("1 km 20 m"), 1020)
                    self.assertAlmostEqual(convert("1 m 50 cm", "mm"), 1500)

                def test_describe(self):
                    self.assertEqual(describe("3 m", "feet"), "9.843 ft")

                def test_errors(self):
                    for bad in ["5", "ft", "3 parsecs", "5 ft -3 in", "", "1..5 m"]:
                        with self.assertRaises(ValueError, msg=bad):
                            parse(bad)

                def test_metric_unchanged(self):
                    self.assertAlmostEqual(parse("3.5 km"), 3500)
                    self.assertAlmostEqual(parse("-2 cm"), -0.02)
            '''),
    },
    "solution": {
        "units/table.py@patch": [
            ('FACTORS = {"m": 1.0, "km": 1000.0, "cm": 0.01, "mm": 0.001}',
             'FACTORS = {"m": 1.0, "km": 1000.0, "cm": 0.01, "mm": 0.001,\n'
             '           "in": 0.0254, "ft": 0.3048, "yd": 0.9144, "mi": 1609.344}'),
            ('"millimeters": "mm"}',
             '"millimeters": "mm",\n           "inch": "in", "inches": "in", "foot": "ft", "feet": "ft", '
             '"yard": "yd", "yards": "yd",\n           "mile": "mi", "miles": "mi"}'),
        ],
        "units/parse.py": d(r'''
            import re

            from .table import FACTORS, resolve

            LENGTH = re.compile(r"^\s*(-)?\s*((?:\d+(?:\.\d+)?\s*[A-Za-z]+\s*)+)$")
            PART = re.compile(r"(\d+(?:\.\d+)?)\s*([A-Za-z]+)")


            def parse(text):
                """Parse a length such as '3.5 km' or '5 ft 3 in' and return it in metres."""
                m = LENGTH.match(text)
                if not m:
                    raise ValueError(f"cannot parse {text!r}")
                total = sum(float(v) * FACTORS[resolve(u)] for v, u in PART.findall(m.group(2)))
                return -total if m.group(1) else total
            ''').lstrip(),
    },
})
