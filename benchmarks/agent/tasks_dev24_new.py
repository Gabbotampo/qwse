"""agent-dev-24-v1, the 8 new DEV repositories (the other 4 are agent-dev-v1's, imported unchanged).
Written 2026-11-15 by the AI assistant (Claude, Anthropic) for this project, in the agent-v1 format. DEV only: never
used for calibration or for a held-out claim. Topics are disjoint from the 12 held-out agent-v1 repositories and
from agent-dev-v1 (checked by benchmarks/agent/check_dev24.py)."""
from textwrap import dedent as d

TASKS = []

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "dev24_py_csv_import_trace", "category": "stack trace",
    "issue": d("""\
        Importing our contacts export crashes, although the file opens fine in a spreadsheet:

        ```
        $ python scripts/import_contacts.py data/contacts.csv
        Traceback (most recent call last):
          File "scripts/import_contacts.py", line 9, in <module>
            contacts = load_contacts(sys.argv[1])
          File "importer/load.py", line 17, in load_contacts
            out.append(Contact(name=row["name"], email=row["email"], age=int(row["age"])))
        KeyError: 'name'
        ```

        Make the importer read standard CSV files like this one correctly (the tests: `python -m unittest -q`)."""),
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "README.md": d("""\
            # importer

            Loads contact lists exported as CSV (UTF-8, header row, any column order) into `Contact` objects.
            Exports from office software may start with a byte-order mark and quote fields that contain commas
            or quotes (RFC 4180). Blank lines are ignored.
            """),
        "importer/__init__.py": "",
        "importer/reader.py": d('''\
            def read_rows(path):
                """Read a CSV file with a header row and return a list of dicts (keys from the header)."""
                with open(path, encoding="utf-8") as fh:
                    lines = [line.rstrip("\\n") for line in fh if line.strip()]
                header = lines[0].split(",")
                return [dict(zip(header, line.split(","))) for line in lines[1:]]
            '''),
        "importer/load.py": d('''\
            from dataclasses import dataclass

            from .reader import read_rows


            @dataclass
            class Contact:
                name: str
                email: str
                age: int


            def load_contacts(path):
                """Contacts of a CSV export, in file order."""
                out = []
                for row in read_rows(path):
                    out.append(Contact(name=row["name"], email=row["email"], age=int(row["age"])))
                return out
            '''),
        "scripts/import_contacts.py": d('''\
            import os
            import sys

            sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

            from importer.load import load_contacts  # noqa: E402

            if __name__ == "__main__":
                contacts = load_contacts(sys.argv[1])
                print(f"{len(contacts)} contacts imported")
            '''),
        "data/contacts.csv": "\ufeffname,email,age\nAda Lovelace,ada@example.org,36\n\"Doe, John Jr.\",john@example.org,41\n"
                             "Grace Hopper,grace@example.org,85\n",
        "tests/__init__.py": "",
        "tests/test_load.py": d('''\
            import os
            import unittest

            from importer.load import load_contacts

            DATA = os.path.join(os.path.dirname(__file__), "..", "data", "contacts.csv")


            class LoadTest(unittest.TestCase):
                def test_sample_file(self):
                    contacts = load_contacts(DATA)
                    self.assertEqual([c.name for c in contacts], ["Ada Lovelace", "Doe, John Jr.", "Grace Hopper"])
                    self.assertEqual(contacts[1].age, 41)


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_import.py": d('''\
            import os
            import tempfile
            import unittest

            from importer.load import Contact, load_contacts
            from importer.reader import read_rows


            class HiddenImport(unittest.TestCase):
                def write(self, text):
                    fd, p = tempfile.mkstemp(suffix=".csv")
                    with os.fdopen(fd, "w", encoding="utf-8", newline="") as fh:
                        fh.write(text)
                    self.addCleanup(os.unlink, p)
                    return p

                def test_bom_quotes_crlf_blank_lines(self):
                    p = self.write('\\ufeffname,email,age\\r\\n"Smith, Ann ""Annie""",ann@example.org,29\\r\\n\\r\\n'
                                   'Bo,bo@example.org,7\\r\\n')
                    cs = load_contacts(p)
                    self.assertEqual([(c.name, c.email, c.age) for c in cs],
                                     [('Smith, Ann "Annie"', "ann@example.org", 29), ("Bo", "bo@example.org", 7)])

                def test_reader_keys(self):
                    p = self.write('\\ufeffa,b\\n1,"x,y"\\n')
                    self.assertEqual(read_rows(p), [{"a": "1", "b": "x,y"}])

                def test_column_order_free(self):
                    p = self.write("age,name,email\\n50,Lin,lin@example.org\\n")
                    self.assertEqual(load_contacts(p)[0], Contact("Lin", "lin@example.org", 50))
            '''),
    },
    "solution": {
        "importer/reader.py": d('''\
            import csv


            def read_rows(path):
                """Read a CSV file with a header row and return a list of dicts (keys from the header)."""
                with open(path, encoding="utf-8-sig", newline="") as fh:
                    return [dict(r) for r in csv.DictReader(fh)]
            '''),
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "dev24_py_textkit_rename", "category": "refactor",
    "issue": "In the `textkit` package, rename `wc` to `count_words` (the short name keeps confusing people) and "
             "update every caller inside the package to the new name. External code still imports "
             "`textkit.stats.wc`: keep it as a deprecated alias that emits a DeprecationWarning and returns the "
             "same result. Behaviour must not change. Update the README. Tests: `python -m unittest -q`.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "README.md": d("""\
            # textkit

            - `textkit.stats.wc(text)`: number of words (runs of letters, digits, apostrophes or hyphens).
            - `textkit.summary.describe(text)`: a one-line description with words, lines and average word length.
            - `textkit.batch.word_counts(paths)`: words per file, as a dict.
            - `python -m textkit.cli FILE...` prints the word count of each file.
            """),
        "textkit/__init__.py": "",
        "textkit/stats.py": d('''\
            import re

            WORD = re.compile(r"[\\w'-]+")


            def wc(text):
                """Number of words in text."""
                return len(WORD.findall(text))


            def avg_word_length(text):
                ws = WORD.findall(text)
                return round(sum(len(w) for w in ws) / len(ws), 2) if ws else 0.0
            '''),
        "textkit/summary.py": d('''\
            from .stats import avg_word_length, wc


            def describe(text):
                lines = text.count("\\n") + (1 if text and not text.endswith("\\n") else 0)
                return f"{wc(text)} words, {lines} lines, average word length {avg_word_length(text)}"
            '''),
        "textkit/batch.py": d('''\
            from pathlib import Path

            from . import stats


            def word_counts(paths):
                return {str(p): stats.wc(Path(p).read_text(encoding="utf-8")) for p in paths}
            '''),
        "textkit/cli.py": d('''\
            import sys

            from .batch import word_counts


            def main(argv=None):
                argv = sys.argv[1:] if argv is None else argv
                for path, n in word_counts(argv).items():
                    print(f"{n:>7} {path}")
                return 0


            if __name__ == "__main__":
                raise SystemExit(main())
            '''),
        "tests/__init__.py": "",
        "tests/test_textkit.py": d('''\
            import unittest

            from textkit.summary import describe


            class TextkitTest(unittest.TestCase):
                def test_describe(self):
                    self.assertEqual(describe("it's a well-known fact\\nsecond line\\n"),
                                     "6 words, 2 lines, average word length 4.83")


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_alias.py": d('''\
            import os
            import pathlib
            import tempfile
            import unittest
            import warnings

            import textkit
            from textkit import stats
            from textkit.batch import word_counts
            from textkit.summary import describe

            PKG = pathlib.Path(textkit.__file__).resolve().parent


            class HiddenAlias(unittest.TestCase):
                def test_count_words(self):
                    self.assertEqual(stats.count_words("one two  three"), 3)
                    self.assertEqual(stats.count_words(""), 0)

                def test_alias_warns(self):
                    with warnings.catch_warnings(record=True) as w:
                        warnings.simplefilter("always")
                        self.assertEqual(stats.wc("a b"), 2)
                    self.assertTrue(any(issubclass(x.category, DeprecationWarning) for x in w))

                def test_callers_use_new_name(self):
                    for p in PKG.rglob("*.py"):
                        if p.name != "stats.py":
                            self.assertIsNone(__import__("re").search(r"\\bwc\\b", p.read_text()), p.name)
                    fd, f = tempfile.mkstemp(suffix=".txt")
                    os.write(fd, "x y z".encode())
                    os.close(fd)
                    self.addCleanup(os.unlink, f)
                    with warnings.catch_warnings():
                        warnings.simplefilter("error", DeprecationWarning)
                        self.assertEqual(word_counts([f]), {f: 3})
                        self.assertEqual(describe("a b"), "2 words, 1 lines, average word length 1.0")
            '''),
    },
    "solution": {
        "textkit/stats.py@patch": [
            ('import re\n', 'import re\nimport warnings\n'),
            ('def wc(text):\n    """Number of words in text."""\n    return len(WORD.findall(text))\n',
             'def count_words(text):\n    """Number of words in text."""\n    return len(WORD.findall(text))\n\n\n'
             'def wc(text):\n    """Deprecated alias of count_words."""\n'
             '    warnings.warn("wc is deprecated; use count_words", DeprecationWarning, stacklevel=2)\n'
             '    return count_words(text)\n')],
        "textkit/summary.py@patch": [("from .stats import avg_word_length, wc", "from .stats import avg_word_length, count_words"),
                                     ("{wc(text)} words", "{count_words(text)} words")],
        "textkit/batch.py@patch": [("stats.wc(Path(p)", "stats.count_words(Path(p)")],
        "README.md@patch": [("`textkit.stats.wc(text)`", "`textkit.stats.count_words(text)`")],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "dev24_py_memo_calls", "category": "performance debugging",
    "issue": "Pricing a cart of a few hundred lines is very slow. Profiling shows that the remote lookup "
             "`fetch_rate` runs once per cart line, although a cart only has a handful of distinct (region, tier) "
             "pairs, and the memoisation helper apparently does not help. Make repeated identical lookups hit the "
             "cache without changing any result. `tests/test_speed.py` counts the lookups; run the suite with "
             "`python -m unittest -q`.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "README.md": d("""\
            # pricing

            `price_cart(lines)` prices `(unit_cents, qty, region, tier)` lines with a rate multiplier per
            (region, tier), looked up remotely by `rates.fetch_rate(region, tier)` (slow: cache it).
            `report.rate_table(regions, tiers)` lists the rates. `memo.memoize` caches a function's results by
            its arguments.
            """),
        "pricing/__init__.py": "",
        "pricing/memo.py": d('''\
            import functools


            def memoize(fn):
                """Cache the results of fn by its arguments."""
                cache = {}

                @functools.wraps(fn)
                def wrapper(*args, **kwargs):
                    if args not in cache:
                        cache[args] = fn(*args, **kwargs)
                    return cache[args]

                wrapper.cache = cache
                return wrapper
            '''),
        "pricing/rates.py": d('''\
            CALLS = {"fetch_rate": 0}
            TABLE = {("eu", "gold"): 0.80, ("eu", "basic"): 1.00, ("us", "gold"): 0.85, ("us", "basic"): 1.05}


            def fetch_rate(region, tier):
                """Rate multiplier for a customer segment (simulates a slow remote lookup)."""
                CALLS["fetch_rate"] += 1
                return TABLE[(region, tier)]
            '''),
        "pricing/cart.py": d('''\
            from .memo import memoize
            from .rates import fetch_rate


            def price_cart(lines):
                """lines: (unit_cents, qty, region, tier). Total in cents, each line rounded to the cent."""
                total = 0
                for unit, qty, region, tier in lines:
                    rate = memoize(fetch_rate)(region, tier)
                    total += round(unit * qty * rate)
                return total
            '''),
        "pricing/report.py": d('''\
            from .rates import fetch_rate


            def rate_table(regions, tiers):
                return {(r, t): fetch_rate(r, tier=t) for r in regions for t in tiers}
            '''),
        "tests/__init__.py": "",
        "tests/test_speed.py": d('''\
            import unittest

            from pricing import rates
            from pricing.cart import price_cart

            LINES = [(100 + i, 1 + i % 3, ["eu", "us"][i % 2], ["basic", "gold"][i % 3 == 0]) for i in range(500)]


            class SpeedTest(unittest.TestCase):
                def test_few_lookups(self):
                    rates.CALLS["fetch_rate"] = 0
                    want = sum(round(u * q * rates.TABLE[(r, t)]) for u, q, r, t in LINES)
                    self.assertEqual(price_cart(LINES), want)
                    self.assertLessEqual(rates.CALLS["fetch_rate"], 4)


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_memo.py": d('''\
            import unittest

            from pricing import rates
            from pricing.cart import price_cart
            from pricing.memo import memoize
            from pricing.report import rate_table


            class HiddenMemo(unittest.TestCase):
                def test_kwargs_are_part_of_the_key(self):
                    calls = []

                    def f(a, b=1):
                        calls.append((a, b))
                        return a * 10 + b

                    g = memoize(f)
                    self.assertEqual([g(1, b=2), g(1, b=3), g(1, b=2), g(1)], [12, 13, 12, 11])
                    self.assertEqual(len(calls), 3)

                def test_rate_table_correct_and_cached(self):
                    rates.CALLS["fetch_rate"] = 0
                    regions, tiers = ["eu", "us"], ["gold", "basic"]
                    want = {(r, t): rates.TABLE[(r, t)] for r in regions for t in tiers}
                    self.assertEqual(rate_table(regions, tiers), want)
                    self.assertEqual(rate_table(regions, tiers), want)
                    lines = [(250, 2, r, t) for r in regions for t in tiers] * 50
                    self.assertEqual(price_cart(lines), sum(round(u * q * rates.TABLE[(r, t)]) for u, q, r, t in lines))
                    self.assertLessEqual(rates.CALLS["fetch_rate"], 8)
            '''),
    },
    "solution": {
        "pricing/memo.py@patch": [
            ("        if args not in cache:\n            cache[args] = fn(*args, **kwargs)\n        return cache[args]\n",
             "        key = (args, tuple(sorted(kwargs.items())))\n        if key not in cache:\n"
             "            cache[key] = fn(*args, **kwargs)\n        return cache[key]\n")],
        "pricing/rates.py@patch": [
            ('CALLS = {"fetch_rate": 0}', 'from .memo import memoize\n\nCALLS = {"fetch_rate": 0}'),
            ("def fetch_rate(region, tier):", "@memoize\ndef fetch_rate(region, tier):")],
        "pricing/cart.py@patch": [("from .memo import memoize\n", ""),
                                  ("memoize(fetch_rate)(region, tier)", "fetch_rate(region, tier)")],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "dev24_py_monthly_schedule", "category": "multi-file bug",
    "issue": "Monthly jobs scheduled on day 29, 30 or 31 crash or are planned wrongly, and a job whose start date "
             "falls exactly on its run day skips the first run. Fix the scheduler so that it follows the README. "
             "Tests: `python -m unittest -q`.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "README.md": d("""\
            # sched

            `occurrences(start, day, count)` returns the first `count` run dates **on or after** `start` of a
            monthly job that runs on day `day` (1-31) of every month. In a month shorter than `day`, the job runs
            on the last day of that month. A `day` outside 1-31 raises `ValueError`.
            """),
        "sched/__init__.py": "",
        "sched/calendar_utils.py": d('''\
            import datetime


            def last_day(year, month):
                """Number of the last day of the given month."""
                first_next = datetime.date(year, month + 1, 1)
                return (first_next - datetime.timedelta(days=1)).day
            '''),
        "sched/recur.py": d('''\
            import datetime

            from .calendar_utils import last_day  # noqa: F401  (used for short months)


            def run_date(year, month, day):
                """Run date in the given month of a monthly job on `day`."""
                return datetime.date(year, month, day)
            '''),
        "sched/plan.py": d('''\
            from .recur import run_date


            def occurrences(start, day, count):
                out = []
                y, m = start.year, start.month
                while len(out) < count:
                    d = run_date(y, m, day)
                    if d > start:
                        out.append(d)
                    m += 1
                    if m > 12:
                        y, m = y + 1, 1
                return out
            '''),
        "tests/__init__.py": "",
        "tests/test_plan.py": d('''\
            import unittest
            from datetime import date

            from sched.plan import occurrences


            class PlanTest(unittest.TestCase):
                def test_mid_month(self):
                    self.assertEqual(occurrences(date(2025, 3, 10), 15, 3),
                                     [date(2025, 3, 15), date(2025, 4, 15), date(2025, 5, 15)])

                def test_month_end(self):
                    self.assertEqual(occurrences(date(2025, 1, 1), 31, 3),
                                     [date(2025, 1, 31), date(2025, 2, 28), date(2025, 3, 31)])


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_plan.py": d('''\
            import unittest
            from datetime import date

            from sched.calendar_utils import last_day
            from sched.plan import occurrences


            class HiddenPlan(unittest.TestCase):
                def test_year_end(self):
                    self.assertEqual(last_day(2025, 12), 31)
                    self.assertEqual(occurrences(date(2025, 11, 20), 30, 3),
                                     [date(2025, 11, 30), date(2025, 12, 30), date(2026, 1, 30)])
                    self.assertEqual(occurrences(date(2025, 12, 1), 31, 2), [date(2025, 12, 31), date(2026, 1, 31)])

                def test_start_on_run_day_and_leap_year(self):
                    self.assertEqual(occurrences(date(2024, 1, 31), 31, 2), [date(2024, 1, 31), date(2024, 2, 29)])
                    self.assertEqual(occurrences(date(2025, 4, 16), 15, 1), [date(2025, 5, 15)])

                def test_invalid_day(self):
                    for bad in (0, 32, -1):
                        with self.assertRaises(ValueError):
                            occurrences(date(2025, 1, 1), bad, 1)
            '''),
    },
    "solution": {
        "sched/calendar_utils.py": d('''\
            import calendar


            def last_day(year, month):
                """Number of the last day of the given month."""
                return calendar.monthrange(year, month)[1]
            '''),
        "sched/recur.py@patch": [
            ("from .calendar_utils import last_day  # noqa: F401  (used for short months)",
             "from .calendar_utils import last_day"),
            ("    return datetime.date(year, month, day)", "    return datetime.date(year, month, min(day, last_day(year, month)))")],
        "sched/plan.py@patch": [
            ("    out = []\n", "    if not 1 <= day <= 31:\n        raise ValueError(f\"day must be 1-31, not {day}\")\n    out = []\n"),
            ("if d > start:", "if d >= start:")],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "dev24_py_build_order", "category": "feature",
    "issue": "Implement `build_order(spec_text, goal)` in `buildgraph/order.py` and the `order GOAL` command of the "
             "CLI, exactly as specified in the README section \"Build order (planned)\". The existing parser and "
             "the `targets` command must keep working. Tests: `python -m unittest -q`.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "README.md": d("""\
            # buildgraph

            Reads Makefile-like dependency specifications: one rule per line, `target: dep1 dep2 ...`; `#` starts
            a comment; a dependency without a rule of its own is a source file and is not built.

            `python -m buildgraph.cli SPEC targets` lists the targets that have a rule.

            ## Build order (planned)

            `build_order(spec_text, goal)` returns the list of targets to build for `goal`:
            - only targets with a rule that `goal` depends on, directly or indirectly, plus `goal` itself;
            - every target comes after all of its dependencies;
            - among targets that could come next, the alphabetically smallest comes first;
            - an unknown `goal` raises `KeyError`;
            - a dependency cycle raises `CycleError` (defined in `buildgraph/order.py`, a subclass of `ValueError`)
              whose message is the cycle, e.g. `a -> b -> a`, starting from its alphabetically smallest target.

            `python -m buildgraph.cli SPEC order GOAL` prints the order, one target per line; on a cycle it prints
            `cycle: <message>` to standard error and exits with status 1.
            """),
        "buildgraph/__init__.py": "",
        "buildgraph/parser.py": d('''\
            def parse(spec_text):
                """{target: [dependencies]} in rule order. Later rules for the same target add dependencies."""
                rules = {}
                for raw in spec_text.splitlines():
                    line = raw.split("#", 1)[0].strip()
                    if not line:
                        continue
                    target, _, deps = line.partition(":")
                    target = target.strip()
                    if not target:
                        raise ValueError(f"rule without a target: {raw!r}")
                    rules.setdefault(target, [])
                    rules[target] += [d for d in deps.split() if d not in rules[target]]
                return rules
            '''),
        "buildgraph/order.py": d('''\
            """Build order of a goal (planned; see the README)."""
            '''),
        "buildgraph/cli.py": d('''\
            import sys
            from pathlib import Path

            from .parser import parse


            def main(argv=None):
                argv = sys.argv[1:] if argv is None else argv
                spec, cmd = Path(argv[0]).read_text(encoding="utf-8"), argv[1]
                if cmd == "targets":
                    for t in parse(spec):
                        print(t)
                    return 0
                print(f"unknown command {cmd}", file=sys.stderr)
                return 2


            if __name__ == "__main__":
                raise SystemExit(main())
            '''),
        "tests/__init__.py": "",
        "tests/test_parser.py": d('''\
            import unittest

            from buildgraph.parser import parse


            class ParserTest(unittest.TestCase):
                def test_rules(self):
                    spec = "app: main.o util.o  # link\\nmain.o: main.c util.h\\n\\nutil.o: util.c util.h\\napp: util.o\\n"
                    self.assertEqual(parse(spec), {"app": ["main.o", "util.o"], "main.o": ["main.c", "util.h"],
                                                   "util.o": ["util.c", "util.h"]})


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_order.py": d('''\
            import contextlib
            import io
            import os
            import tempfile
            import unittest

            from buildgraph import cli
            from buildgraph.order import CycleError, build_order

            SPEC = ("app: main.o util.o lib.a\\nmain.o: main.c gen.h\\nutil.o: util.c\\nlib.a: z.o b.o\\n"
                    "z.o: z.c\\nb.o: b.c gen.h\\ngen.h: gen.py\\ndocs: README.md\\n")


            class HiddenOrder(unittest.TestCase):
                def test_order(self):
                    self.assertEqual(build_order(SPEC, "app"), ["gen.h", "b.o", "main.o", "util.o", "z.o", "lib.a", "app"])
                    self.assertEqual(build_order(SPEC, "lib.a"), ["gen.h", "b.o", "z.o", "lib.a"])
                    self.assertEqual(build_order(SPEC, "docs"), ["docs"])

                def test_unknown_goal(self):
                    with self.assertRaises(KeyError):
                        build_order(SPEC, "main.c")

                def test_cycle(self):
                    with self.assertRaises(CycleError) as cm:
                        build_order("x: y\\ny: z\\nz: x w\\nw:\\n", "x")
                    self.assertEqual(str(cm.exception), "x -> y -> z -> x")
                    self.assertTrue(issubclass(CycleError, ValueError))
                    with self.assertRaises(CycleError) as cm:
                        build_order("top: q\\nq: p\\np: q\\n", "top")
                    self.assertEqual(str(cm.exception), "p -> q -> p")

                def test_cli(self):
                    fd, f = tempfile.mkstemp(suffix=".spec")
                    os.write(fd, b"all: b a\\na:\\nb: a\\nc: c\\n")
                    os.close(fd)
                    self.addCleanup(os.unlink, f)
                    out, err = io.StringIO(), io.StringIO()
                    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                        self.assertEqual(cli.main([f, "order", "all"]), 0)
                        self.assertEqual(cli.main([f, "order", "c"]), 1)
                        self.assertEqual(cli.main([f, "targets"]), 0)
                    self.assertEqual(out.getvalue().split(), ["a", "b", "all", "all", "a", "b", "c"])
                    self.assertIn("cycle: c -> c", err.getvalue())
            '''),
    },
    "solution": {
        "buildgraph/order.py": d('''\
            """Build order of a goal (see the README)."""
            import heapq

            from .parser import parse


            class CycleError(ValueError):
                pass


            def _cycle(rules, nodes):
                """A cycle inside nodes, as a message starting from its smallest target."""
                for start in sorted(nodes):
                    path, seen = [start], {start}
                    stack = [iter(sorted(d for d in rules[start] if d in nodes))]
                    while stack:
                        for nxt in stack[-1]:
                            if nxt == start:
                                return " -> ".join(path + [start])
                            if nxt not in seen:
                                seen.add(nxt)
                                path.append(nxt)
                                stack.append(iter(sorted(d for d in rules[nxt] if d in nodes)))
                                break
                        else:
                            stack.pop()
                            path.pop()
                raise AssertionError("no cycle found")


            def build_order(spec_text, goal):
                rules = parse(spec_text)
                if goal not in rules:
                    raise KeyError(goal)
                needed, todo = set(), [goal]
                while todo:
                    t = todo.pop()
                    if t in needed:
                        continue
                    needed.add(t)
                    todo += [d for d in rules[t] if d in rules]
                deps = {t: {d for d in rules[t] if d in needed} for t in needed}
                users = {t: set() for t in needed}
                for t, ds in deps.items():
                    for dep in ds:
                        users[dep].add(t)
                ready = [t for t in needed if not deps[t]]
                heapq.heapify(ready)
                out, left = [], {t: len(ds) for t, ds in deps.items()}
                while ready:
                    t = heapq.heappop(ready)
                    out.append(t)
                    for u in users[t]:
                        left[u] -= 1
                        if left[u] == 0:
                            heapq.heappush(ready, u)
                if len(out) < len(needed):
                    stuck = {t for t in needed if t not in out}
                    raise CycleError(_cycle(rules, stuck))
                return out
            '''),
        "buildgraph/cli.py@patch": [
            ("from .parser import parse\n", "from .order import CycleError, build_order\nfrom .parser import parse\n"),
            ('    print(f"unknown command {cmd}", file=sys.stderr)\n',
             '    if cmd == "order":\n        try:\n            order = build_order(spec, argv[2])\n'
             '        except CycleError as exc:\n            print(f"cycle: {exc}", file=sys.stderr)\n'
             '            return 1\n        for t in order:\n            print(t)\n        return 0\n'
             '    print(f"unknown command {cmd}", file=sys.stderr)\n')],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "dev24_js_template_render", "category": "multi-file bug",
    "issue": "Our tiny template engine produces wrong HTML: escaped text is escaped twice, missing values print "
             "\"undefined\", and inside a section the outer values cannot be used. Fix the engine so that it "
             "follows the README. Tests: `node test/render.test.cjs`.",
    "test_cmd": "node test/render.test.cjs",
    "grade_cmd": "node test/render.test.cjs && node test/hidden.test.cjs",
    "repo": {
        "README.md": d("""\
            # tpl

            `render(template, data)` from `src/render.js`.

            - `{{name}}` inserts a value, HTML-escaped (`&`, `<`, `>`, `"` and `'` become `&amp;`, `&lt;`, `&gt;`,
              `&quot;` and `&#39;`). `{{{name}}}` inserts it unescaped. Dotted names (`{{user.name}}`) walk into
              objects. A missing value inserts nothing; `0` inserts `0`.
            - `{{#name}}...{{/name}}` is a section. An array repeats the body once per item, with the item as the
              innermost context. A non-empty object renders the body once with the object as innermost context.
              Another truthy value renders the body once; a falsy value or an empty array renders nothing.
            - A name is looked up from the innermost context outwards: the first context that has the first part
              of the name is used. Sections nest. An unclosed section is an error.
            """),
        "src/escape.js": d('''\
            // HTML-escape a value for insertion into text or attribute values.
            function escapeHtml(v) {
              return String(v).replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/&/g, '&amp;').replace(/"/g, '&quot;');
            }
            module.exports = { escapeHtml };
            '''),
        "src/lookup.js": d('''\
            // Resolve a dotted name against a stack of contexts (innermost last).
            function lookup(stack, name) {
              let v = stack[stack.length - 1];
              for (const part of name.split('.')) v = v == null ? undefined : v[part];
              return v;
            }
            module.exports = { lookup };
            '''),
        "src/render.js": d(r'''
            const { escapeHtml } = require('./escape');
            const { lookup } = require('./lookup');

            const TAG = /\{\{(\{?)([#/]?)\s*([\w.]+)\s*\}?\}\}/g;

            function tokenize(tpl) {
              const out = [];
              let last = 0;
              for (const m of tpl.matchAll(TAG)) {
                if (m.index > last) out.push({ type: 'text', value: tpl.slice(last, m.index) });
                const type = m[1] ? 'raw' : m[2] === '#' ? 'open' : m[2] === '/' ? 'close' : 'var';
                out.push({ type, name: m[3] });
                last = m.index + m[0].length;
              }
              if (last < tpl.length) out.push({ type: 'text', value: tpl.slice(last) });
              return out;
            }

            function parse(tokens) {
              const root = { name: null, children: [] };
              const stack = [root];
              for (const t of tokens) {
                const top = stack[stack.length - 1];
                if (t.type === 'open') {
                  const node = { type: 'section', name: t.name, children: [] };
                  top.children.push(node);
                  stack.push(node);
                } else if (t.type === 'close') {
                  if (top.name !== t.name) throw new Error(`unexpected {{/${t.name}}}`);
                  stack.pop();
                } else top.children.push(t);
              }
              if (stack.length > 1) throw new Error(`unclosed {{#${stack[stack.length - 1].name}}}`);
              return root.children;
            }

            function renderNodes(nodes, ctx) {
              let s = '';
              for (const n of nodes) {
                if (n.type === 'text') s += n.value;
                else if (n.type === 'var') s += escapeHtml(lookup(ctx, n.name));
                else if (n.type === 'raw') s += lookup(ctx, n.name);
                else {
                  const v = lookup(ctx, n.name);
                  if (Array.isArray(v)) for (const item of v) s += renderNodes(n.children, [item]);
                  else if (v) s += renderNodes(n.children, ctx);
                }
              }
              return s;
            }

            function render(tpl, data) {
              return renderNodes(parse(tokenize(tpl)), [data]);
            }
            module.exports = { render };
            ''').lstrip(),
        "test/render.test.cjs": d('''\
            const assert = require('node:assert/strict');
            const { render } = require('../src/render');
            assert.equal(render('Hello {{name}}', { name: 'World' }), 'Hello World');
            assert.equal(render('<p>{{text}}</p>', { text: '<b>x</b>' }), '<p>&lt;b&gt;x&lt;/b&gt;</p>');
            assert.equal(render('{{#items}}[{{name}}]{{/items}}', { items: [{ name: 'a' }, { name: 'b' }] }), '[a][b]');
            console.log('OK');
            '''),
    },
    "hidden": {
        "test/hidden.test.cjs": d('''\
            const assert = require('node:assert/strict');
            const { render } = require('../src/render');
            assert.equal(render('Hi {{name}}!', { name: 'Ann & "Bo"' }), 'Hi Ann &amp; &quot;Bo&quot;!');
            assert.equal(render('{{x}}', { x: "it's" }), 'it&#39;s');
            assert.equal(render('[{{missing}}][{{a.b.c}}]', { a: {} }), '[][]');
            assert.equal(render('{{n}}', { n: 0 }), '0');
            assert.equal(render('{{{html}}}', { html: '<i>x</i>' }), '<i>x</i>');
            assert.equal(render('{{user.name}}', { user: { name: 'Zoe' } }), 'Zoe');
            assert.equal(render('{{#items}}{{name}}@{{shop}};{{/items}}',
              { shop: 'S', items: [{ name: 'a' }, { name: 'b', shop: 'T' }] }), 'a@S;b@T;');
            assert.equal(render('{{#user}}{{name}}{{/user}}', { user: { name: 'Q' }, name: 'outer' }), 'Q');
            assert.equal(render('{{#flag}}yes{{/flag}}{{#none}}no{{/none}}{{#empty}}e{{/empty}}',
              { flag: true, none: false, empty: [] }), 'yes');
            assert.equal(render('{{#a}}{{#b}}{{v}}{{/b}}{{/a}}', { a: [{ b: [{ v: 1 }, { v: 2 }] }, { b: [] }] }), '12');
            assert.throws(() => render('{{#a}}x', { a: true }), /unclosed/);
            console.log('OK');
            '''),
    },
    "solution": {
        "src/escape.js": d('''\
            // HTML-escape a value for insertion into text or attribute values.
            function escapeHtml(v) {
              return String(v).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
                .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
            }
            module.exports = { escapeHtml };
            '''),
        "src/lookup.js": d('''\
            // Resolve a dotted name against a stack of contexts (innermost last).
            function lookup(stack, name) {
              const [head, ...rest] = name.split('.');
              for (let i = stack.length - 1; i >= 0; i--) {
                const ctx = stack[i];
                if (ctx != null && typeof ctx === 'object' && head in ctx) {
                  let v = ctx[head];
                  for (const part of rest) v = v == null ? undefined : v[part];
                  return v == null ? '' : v;
                }
              }
              return '';
            }
            module.exports = { lookup };
            '''),
        "src/render.js@patch": [
            ("for (const item of v) s += renderNodes(n.children, [item]);",
             "for (const item of v) s += renderNodes(n.children, [...ctx, item]);"),
            ("else if (v) s += renderNodes(n.children, ctx);",
             "else if (v && typeof v === 'object') s += renderNodes(n.children, [...ctx, v]);\n"
             "      else if (v) s += renderNodes(n.children, ctx);"),
        ],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "dev24_c_bitset", "category": "multi-file bug",
    "issue": "The bitset library corrupts memory and gives wrong answers for bit positions of 32 and above. The "
             "test program aborts under the sanitizers. Fix the library (keep `include/bitset.h` as the public "
             "API). Build and run the tests with: `gcc -std=c11 -Wall -O1 -g -fsanitize=address,undefined "
             "-fno-sanitize-recover=all -Iinclude src/bitset.c tests/test_bitset.c -o t && ./t`.",
    "test_cmd": "gcc -std=c11 -Wall -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Iinclude "
                "src/bitset.c tests/test_bitset.c -o t && ./t",
    "grade_cmd": "gcc -std=c11 -Wall -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all -Iinclude "
                 "src/bitset.c tests/test_bitset.c -o t && ./t && gcc -std=c11 -Wall -O1 -g "
                 "-fsanitize=address,undefined -fno-sanitize-recover=all -Iinclude src/bitset.c "
                 "tests/hidden_bitset.c -o h && ./h",
    "repo": {
        "README.md": "# bitset\n\nFixed-size bitset over 64-bit words. API in `include/bitset.h`.\n",
        "include/bitset.h": d('''\
            #ifndef BITSET_H
            #define BITSET_H
            #include <stddef.h>
            #include <stdint.h>

            typedef struct {
                size_t nbits;
                uint64_t *words;
            } bitset;

            int bitset_init(bitset *b, size_t nbits);   /* all bits clear; 0, or -1 if allocation fails */
            void bitset_free(bitset *b);
            void bitset_set(bitset *b, size_t i);
            void bitset_clear(bitset *b, size_t i);
            int bitset_test(const bitset *b, size_t i);
            size_t bitset_count(const bitset *b);       /* number of set bits */
            void bitset_set_range(bitset *b, size_t lo, size_t hi);  /* set bits lo .. hi-1 */
            #endif
            '''),
        "src/bitset.c": d('''\
            #include "bitset.h"

            #include <stdlib.h>

            #define WORD_BITS 64

            static size_t nwords(size_t nbits) { return nbits / WORD_BITS; }

            int bitset_init(bitset *b, size_t nbits) {
                b->nbits = nbits;
                b->words = calloc(nwords(nbits) ? nwords(nbits) : 1, sizeof(uint64_t));
                return b->words ? 0 : -1;
            }

            void bitset_free(bitset *b) {
                free(b->words);
                b->words = NULL;
                b->nbits = 0;
            }

            void bitset_set(bitset *b, size_t i) { b->words[i / WORD_BITS] |= 1u << (i % WORD_BITS); }

            void bitset_clear(bitset *b, size_t i) { b->words[i / WORD_BITS] &= ~(1u << (i % WORD_BITS)); }

            int bitset_test(const bitset *b, size_t i) { return (int) ((b->words[i / WORD_BITS] >> (i % WORD_BITS)) & 1); }

            size_t bitset_count(const bitset *b) {
                size_t n = 0;
                for (size_t w = 0; w < nwords(b->nbits); w++) n += (size_t) __builtin_popcountll(b->words[w]);
                return n;
            }

            void bitset_set_range(bitset *b, size_t lo, size_t hi) {
                for (size_t i = lo; i <= hi; i++) bitset_set(b, i);
            }
            '''),
        "tests/test_bitset.c": d('''\
            #include <assert.h>
            #include <stdio.h>

            #include "bitset.h"

            int main(void) {
                bitset b;
                assert(bitset_init(&b, 100) == 0);
                bitset_set(&b, 3);
                bitset_set(&b, 40);
                bitset_set(&b, 99);
                assert(bitset_test(&b, 3) && bitset_test(&b, 40) && bitset_test(&b, 99));
                assert(!bitset_test(&b, 4));
                assert(bitset_count(&b) == 3);
                bitset_free(&b);
                puts("OK");
                return 0;
            }
            '''),
    },
    "hidden": {
        "tests/hidden_bitset.c": d('''\
            #include <assert.h>
            #include <stdio.h>

            #include "bitset.h"

            int main(void) {
                bitset b;
                assert(bitset_init(&b, 65) == 0);
                bitset_set(&b, 63);
                bitset_set(&b, 64);
                assert(bitset_test(&b, 63) && bitset_test(&b, 64) && bitset_count(&b) == 2);
                bitset_clear(&b, 63);
                assert(!bitset_test(&b, 63) && bitset_test(&b, 64) && bitset_count(&b) == 1);
                bitset_free(&b);

                assert(bitset_init(&b, 200) == 0);
                bitset_set_range(&b, 60, 130);
                assert(bitset_count(&b) == 70);
                assert(!bitset_test(&b, 59) && bitset_test(&b, 60) && bitset_test(&b, 129) && !bitset_test(&b, 130));
                bitset_set_range(&b, 10, 10);
                assert(bitset_count(&b) == 70);
                for (size_t i = 0; i < 200; i += 2) bitset_set(&b, i);
                size_t want = 0;
                for (size_t i = 0; i < 200; i++) want += (i % 2 == 0) || (i >= 60 && i < 130);
                assert(bitset_count(&b) == want);
                bitset_free(&b);

                assert(bitset_init(&b, 64) == 0);
                bitset_set_range(&b, 0, 64);
                assert(bitset_count(&b) == 64);
                bitset_free(&b);

                assert(bitset_init(&b, 0) == 0);
                assert(bitset_count(&b) == 0);
                bitset_free(&b);
                puts("OK");
                return 0;
            }
            '''),
    },
    "solution": {
        "src/bitset.c@patch": [
            ("static size_t nwords(size_t nbits) { return nbits / WORD_BITS; }",
             "static size_t nwords(size_t nbits) { return (nbits + WORD_BITS - 1) / WORD_BITS; }"),
            ("|= 1u << (i % WORD_BITS);", "|= (uint64_t) 1 << (i % WORD_BITS);"),
            ("&= ~(1u << (i % WORD_BITS));", "&= ~((uint64_t) 1 << (i % WORD_BITS));"),
            ("for (size_t i = lo; i <= hi; i++)", "for (size_t i = lo; i < hi; i++)"),
        ],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "dev24_py_latency_p95", "category": "repository understanding",
    "issue": "Operations want the 95th percentile of request latency next to the median. Find out how the median "
             "is computed and where it is exposed, then add `latency_p95_ms` wherever `latency_p50_ms` is "
             "provided (summary, status payload and text dashboard), computed with the same percentile method. "
             "Existing keys and outputs must stay as they are, with the p95 added right after the p50. "
             "Tests: `python -m unittest -q`.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "README.md": d("""\
            # svc

            Small HTTP service skeleton. Handlers record their latency in a `metrics.collector.Collector`; the
            status endpoint and the operator dashboard show per-endpoint summaries.
            """),
        "config.py": 'SERVICE_NAME = "svc"\nVERSION = "1.4.2"\nSTATUS_PATH = "/status"\n',
        "metrics/__init__.py": "",
        "metrics/collector.py": d('''\
            from collections import defaultdict


            class Collector:
                """Latency samples in milliseconds, per endpoint."""

                def __init__(self):
                    self.samples = defaultdict(list)

                def record(self, endpoint, ms):
                    self.samples[endpoint].append(float(ms))
            '''),
        "metrics/summary.py": d('''\
            import math


            def percentile(values, p):
                """Nearest-rank percentile: the smallest value with at least p % of the values at or below it."""
                if not values:
                    return None
                s = sorted(values)
                k = max(1, math.ceil(p / 100 * len(s)))
                return s[k - 1]


            def summarize(collector):
                out = {}
                for ep, vals in sorted(collector.samples.items()):
                    out[ep] = {"count": len(vals), "latency_mean_ms": round(sum(vals) / len(vals), 1),
                               "latency_p50_ms": percentile(vals, 50)}
                return out
            '''),
        "api/__init__.py": "",
        "api/handlers.py": d('''\
            import time


            def timed(collector, endpoint):
                """Decorator: record the wall time of each call of the handler under `endpoint`."""
                def wrap(fn):
                    def inner(*a, **k):
                        t0 = time.perf_counter()
                        try:
                            return fn(*a, **k)
                        finally:
                            collector.record(endpoint, (time.perf_counter() - t0) * 1000)
                    return inner
                return wrap
            '''),
        "api/status.py": d('''\
            from metrics.summary import summarize

            FIELDS = ("count", "latency_mean_ms", "latency_p50_ms")


            def status_payload(collector, version):
                s = summarize(collector)
                return {"version": version, "endpoints": {ep: {k: v[k] for k in FIELDS} for ep, v in s.items()}}
            '''),
        "dashboard.py": d('''\
            from metrics.summary import summarize


            def render(collector):
                lines = []
                for ep, v in summarize(collector).items():
                    lines.append(f"{ep:<12} n={v['count']:<5} mean={v['latency_mean_ms']}ms p50={v['latency_p50_ms']}ms")
                return "\\n".join(lines)
            '''),
        "utils/__init__.py": "",
        "utils/timefmt.py": d('''\
            def human_ms(ms):
                """1234.5 -> '1.23 s', 12.3 -> '12.3 ms'."""
                return f"{ms / 1000:.2f} s" if ms >= 1000 else f"{ms:.1f} ms"
            '''),
        "tests/__init__.py": "",
        "tests/test_status.py": d('''\
            import unittest

            from api.status import status_payload
            from metrics.collector import Collector


            class StatusTest(unittest.TestCase):
                def test_payload(self):
                    c = Collector()
                    for ms in (10, 20, 30):
                        c.record("/x", ms)
                    p = status_payload(c, "1.0")
                    self.assertEqual(p["version"], "1.0")
                    self.assertEqual(p["endpoints"]["/x"]["latency_p50_ms"], 20.0)
                    self.assertEqual(p["endpoints"]["/x"]["count"], 3)


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_p95.py": d('''\
            import unittest

            import dashboard
            from api.status import status_payload
            from metrics.collector import Collector
            from metrics.summary import percentile, summarize


            def collector():
                c = Collector()
                for i in range(1, 101):
                    c.record("/a", i)
                c.record("/b", 5)
                return c


            class HiddenP95(unittest.TestCase):
                def test_summary(self):
                    s = summarize(collector())
                    self.assertEqual((s["/a"]["latency_p50_ms"], s["/a"]["latency_p95_ms"]), (50.0, 95.0))
                    self.assertEqual(s["/b"]["latency_p95_ms"], 5.0)
                    self.assertEqual(percentile([1, 2, 3, 4], 95), 4)

                def test_status(self):
                    p = status_payload(collector(), "1.2")
                    self.assertEqual(list(p["endpoints"]["/a"].items()),
                                     [("count", 100), ("latency_mean_ms", 50.5), ("latency_p50_ms", 50.0),
                                      ("latency_p95_ms", 95.0)])

                def test_dashboard(self):
                    lines = dashboard.render(collector()).splitlines()
                    self.assertTrue(lines[0].startswith("/a"))
                    self.assertTrue(lines[0].endswith("mean=50.5ms p50=50.0ms p95=95.0ms"), lines[0])
            '''),
    },
    "solution": {
        "metrics/summary.py@patch": [('"latency_p50_ms": percentile(vals, 50)}',
                                      '"latency_p50_ms": percentile(vals, 50),\n'
                                      '                   "latency_p95_ms": percentile(vals, 95)}')],
        "api/status.py@patch": [('FIELDS = ("count", "latency_mean_ms", "latency_p50_ms")',
                                 'FIELDS = ("count", "latency_mean_ms", "latency_p50_ms", "latency_p95_ms")')],
        "dashboard.py@patch": [("p50={v['latency_p50_ms']}ms\")",
                                "p50={v['latency_p50_ms']}ms p95={v['latency_p95_ms']}ms\")")],
    },
})
