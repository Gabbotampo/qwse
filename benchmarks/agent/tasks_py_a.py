"""agent-v1 tasks, part A (Python). Each task: issue text, repo files, hidden tests, reference solution files.
Written for Phase 3 (2026-11-12); never shown to any model before being frozen."""
from textwrap import dedent as d

TASKS = []

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "py_ledger_rounding", "category": "multi-file bug",
    "issue": "Invoice totals are wrong: some prices lose a cent and totals with a discount do not match what the "
             "README specifies. The test suite (`python -m unittest -q`) fails. Fix the library so the tests pass "
             "and the behaviour matches the README.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "README.md": d("""\
            # ledger

            Tiny invoicing library. Amounts are given as decimal strings (e.g. `"19.99"`) and stored as
            integer cents. Conversions round half up to the cent.

            Rules:
            - `subtotal` = sum of quantity * unit price;
            - `discount` = `discount_percent` of the subtotal, rounded half up to the cent;
            - discounts are applied **before** tax: `tax` = `tax_percent` of (subtotal - discount), rounded half up;
            - `total` = subtotal - discount + tax.
            """),
        "ledger/__init__.py": "from .catalog import Catalog\nfrom .invoice import Invoice\n",
        "ledger/money.py": d('''\
            """Money helpers. All amounts are handled as integer cents internally."""
            from decimal import Decimal, ROUND_HALF_UP


            def to_cents(amount) -> int:
                """Convert a decimal amount (str, int, float or Decimal) to integer cents, rounding half up."""
                return int(float(amount) * 100)


            def from_cents(cents: int) -> str:
                sign = "-" if cents < 0 else ""
                cents = abs(cents)
                return f"{sign}{cents // 100}.{cents % 100:02d}"


            def percent_of(cents: int, percent) -> int:
                """Return percent% of cents, rounded half up to the cent."""
                value = Decimal(cents) * Decimal(str(percent)) / 100
                return int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))
            '''),
        "ledger/catalog.py": d('''\
            from .money import to_cents


            class Catalog:
                """Product catalog: sku -> unit price in cents."""

                def __init__(self, prices: dict):
                    self._prices = {sku: to_cents(p) for sku, p in prices.items()}

                def price_cents(self, sku: str) -> int:
                    try:
                        return self._prices[sku]
                    except KeyError:
                        raise KeyError(f"unknown sku {sku!r}") from None
            '''),
        "ledger/invoice.py": d('''\
            from .money import from_cents, percent_of


            class Invoice:
                def __init__(self, catalog, tax_percent=22, discount_percent=0):
                    self.catalog = catalog
                    self.tax_percent = tax_percent
                    self.discount_percent = discount_percent
                    self.lines = []

                def add(self, sku: str, qty: int = 1) -> None:
                    if qty <= 0:
                        raise ValueError("quantity must be positive")
                    self.lines.append((sku, qty, self.catalog.price_cents(sku)))

                def subtotal(self) -> int:
                    return sum(qty * price for _, qty, price in self.lines)

                def discount(self) -> int:
                    return percent_of(self.subtotal(), self.discount_percent)

                def tax(self) -> int:
                    return percent_of(self.subtotal(), self.tax_percent)

                def total(self) -> int:
                    return self.subtotal() - self.discount() + self.tax()

                def render(self) -> str:
                    rows = [f"{sku:10} x{qty:<3} {from_cents(price * qty):>10}" for sku, qty, price in self.lines]
                    rows += [f"{'subtotal':15}{from_cents(self.subtotal()):>10}",
                             f"{'discount':15}{from_cents(-self.discount()):>10}",
                             f"{'tax':15}{from_cents(self.tax()):>10}",
                             f"{'total':15}{from_cents(self.total()):>10}"]
                    return "\\n".join(rows)
            '''),
        "tests/__init__.py": "",
        "tests/test_invoice.py": d('''\
            import unittest

            from ledger import Catalog, Invoice
            from ledger.money import to_cents

            CAT = Catalog({"pen": "1.10", "book": "19.99", "bag": "0.29"})


            class InvoiceTest(unittest.TestCase):
                def test_to_cents(self):
                    self.assertEqual(to_cents("19.99"), 1999)

                def test_no_discount(self):
                    inv = Invoice(CAT, tax_percent=10)
                    inv.add("pen", 2)
                    self.assertEqual(inv.total(), 242)

                def test_discount_before_tax(self):
                    inv = Invoice(CAT, tax_percent=20, discount_percent=50)
                    inv.add("pen", 10)
                    self.assertEqual(inv.subtotal(), 1100)
                    self.assertEqual(inv.discount(), 550)
                    self.assertEqual(inv.tax(), 110)
                    self.assertEqual(inv.total(), 660)


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_ledger.py": d('''\
            import unittest
            from decimal import Decimal

            from ledger import Catalog, Invoice
            from ledger.money import to_cents, from_cents


            class HiddenLedger(unittest.TestCase):
                def test_to_cents_values(self):
                    self.assertEqual(to_cents("0.29"), 29)
                    self.assertEqual(to_cents("19.99"), 1999)
                    self.assertEqual(to_cents(0.29), 29)
                    self.assertEqual(to_cents(2), 200)
                    self.assertEqual(to_cents(Decimal("1.234")), 123)
                    self.assertEqual(to_cents("0.005"), 1)
                    self.assertEqual(to_cents("4.35"), 435)
                    self.assertEqual(from_cents(to_cents("1.10")), "1.10")

                def test_invoice_mixed(self):
                    cat = Catalog({"pen": "1.10", "book": "19.99", "bag": "0.29"})
                    inv = Invoice(cat, tax_percent=22, discount_percent=10)
                    inv.add("book", 2)
                    inv.add("bag", 3)
                    self.assertEqual(inv.subtotal(), 4085)
                    self.assertEqual(inv.discount(), 409)
                    self.assertEqual(inv.tax(), 809)
                    self.assertEqual(inv.total(), 4485)

                def test_zero_discount_unchanged(self):
                    cat = Catalog({"x": "4.35"})
                    inv = Invoice(cat, tax_percent=22)
                    inv.add("x", 3)
                    self.assertEqual(inv.total(), 1305 + 287)

                def test_render_runs(self):
                    cat = Catalog({"x": "4.35"})
                    inv = Invoice(cat)
                    inv.add("x")
                    self.assertIn("total", inv.render())


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "solution": {
        "ledger/money.py": d('''\
            """Money helpers. All amounts are handled as integer cents internally."""
            from decimal import Decimal, ROUND_HALF_UP


            def to_cents(amount) -> int:
                """Convert a decimal amount (str, int, float or Decimal) to integer cents, rounding half up."""
                value = Decimal(str(amount)) * 100
                return int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))


            def from_cents(cents: int) -> str:
                sign = "-" if cents < 0 else ""
                cents = abs(cents)
                return f"{sign}{cents // 100}.{cents % 100:02d}"


            def percent_of(cents: int, percent) -> int:
                """Return percent% of cents, rounded half up to the cent."""
                value = Decimal(cents) * Decimal(str(percent)) / 100
                return int(value.quantize(Decimal(1), rounding=ROUND_HALF_UP))
            '''),
        "ledger/invoice.py@patch": [("return percent_of(self.subtotal(), self.tax_percent)",
                                     "return percent_of(self.subtotal() - self.discount(), self.tax_percent)")],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "py_todo_json_format", "category": "feature",
    "issue": "Add a `--format` option to the `list` command of the todo CLI. `--format text` (the default) must keep "
             "the current output exactly. `--format json` must print one JSON array with one object per listed task, "
             "with the keys `id`, `title`, `done` and `tags`, sorted by id, and must respect the existing `--all` "
             "filter. Any other format value must be rejected by the argument parser. Run the tests with "
             "`python -m unittest -q`.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "todo/__init__.py": "",
        "todo/models.py": d('''\
            from dataclasses import dataclass, field


            @dataclass
            class Task:
                id: int
                title: str
                done: bool = False
                tags: list = field(default_factory=list)
            '''),
        "todo/storage.py": d('''\
            import json
            from pathlib import Path

            from .models import Task


            class Storage:
                def __init__(self, path):
                    self.path = Path(path)

                def load(self) -> list:
                    if not self.path.exists():
                        return []
                    return [Task(**t) for t in json.loads(self.path.read_text())]

                def save(self, tasks: list) -> None:
                    self.path.write_text(json.dumps([t.__dict__ for t in tasks], indent=1))

                def next_id(self, tasks: list) -> int:
                    return max((t.id for t in tasks), default=0) + 1
            '''),
        "todo/render.py": d('''\
            def render_text(tasks) -> str:
                lines = []
                for t in tasks:
                    mark = "x" if t.done else " "
                    tags = "".join(f" #{tag}" for tag in t.tags)
                    lines.append(f"[{mark}] {t.id} {t.title}{tags}")
                return "\\n".join(lines)
            '''),
        "todo/cli.py": d('''\
            import argparse
            import os
            import sys

            from .models import Task
            from .render import render_text
            from .storage import Storage


            def build_parser() -> argparse.ArgumentParser:
                p = argparse.ArgumentParser(prog="todo")
                sub = p.add_subparsers(dest="cmd", required=True)
                a = sub.add_parser("add")
                a.add_argument("title")
                a.add_argument("--tag", action="append", default=[])
                dn = sub.add_parser("done")
                dn.add_argument("id", type=int)
                ls = sub.add_parser("list")
                ls.add_argument("--all", action="store_true", help="include completed tasks")
                return p


            def main(argv=None, db=None, out=None) -> int:
                out = out or sys.stdout
                args = build_parser().parse_args(argv)
                store = Storage(db or os.environ.get("TODO_DB", "todo.json"))
                tasks = store.load()
                if args.cmd == "add":
                    t = Task(id=store.next_id(tasks), title=args.title, tags=args.tag)
                    tasks.append(t)
                    store.save(tasks)
                    print(f"added {t.id}", file=out)
                elif args.cmd == "done":
                    for t in tasks:
                        if t.id == args.id:
                            t.done = True
                            break
                    else:
                        print(f"no task {args.id}", file=out)
                        return 1
                    store.save(tasks)
                elif args.cmd == "list":
                    shown = sorted((t for t in tasks if args.all or not t.done), key=lambda t: t.id)
                    print(render_text(shown), file=out)
                return 0


            if __name__ == "__main__":
                raise SystemExit(main())
            '''),
        "tests/__init__.py": "",
        "tests/test_cli.py": d('''\
            import io
            import tempfile
            import unittest
            from pathlib import Path

            from todo.cli import main


            class CliTest(unittest.TestCase):
                def setUp(self):
                    self.dir = tempfile.TemporaryDirectory()
                    self.db = str(Path(self.dir.name) / "db.json")

                def tearDown(self):
                    self.dir.cleanup()

                def run_cli(self, *argv):
                    out = io.StringIO()
                    rc = main(list(argv), db=self.db, out=out)
                    return rc, out.getvalue()

                def test_add_and_list_text(self):
                    self.run_cli("add", "buy milk", "--tag", "home")
                    self.run_cli("add", "write report")
                    self.run_cli("done", "2")
                    rc, out = self.run_cli("list")
                    self.assertEqual(rc, 0)
                    self.assertEqual(out, "[ ] 1 buy milk #home\\n")
                    rc, out = self.run_cli("list", "--all")
                    self.assertEqual(out, "[ ] 1 buy milk #home\\n[x] 2 write report\\n")


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_json.py": d('''\
            import io
            import json
            import tempfile
            import unittest
            from contextlib import redirect_stderr
            from pathlib import Path

            from todo.cli import main


            class HiddenJson(unittest.TestCase):
                def setUp(self):
                    self.dir = tempfile.TemporaryDirectory()
                    self.db = str(Path(self.dir.name) / "db.json")
                    for argv in (["add", "b task", "--tag", "x", "--tag", "y"], ["add", "a task"], ["add", "c"]):
                        main(argv, db=self.db, out=io.StringIO())
                    main(["done", "2"], db=self.db, out=io.StringIO())

                def tearDown(self):
                    self.dir.cleanup()

                def run_cli(self, *argv):
                    out = io.StringIO()
                    rc = main(list(argv), db=self.db, out=out)
                    return rc, out.getvalue()

                def test_json_default_filter(self):
                    rc, out = self.run_cli("list", "--format", "json")
                    self.assertEqual(rc, 0)
                    data = json.loads(out)
                    self.assertEqual(data, [{"id": 1, "title": "b task", "done": False, "tags": ["x", "y"]},
                                            {"id": 3, "title": "c", "done": False, "tags": []}])

                def test_json_all(self):
                    rc, out = self.run_cli("list", "--all", "--format", "json")
                    data = json.loads(out)
                    self.assertEqual([t["id"] for t in data], [1, 2, 3])
                    self.assertIs(data[1]["done"], True)
                    self.assertEqual(set(data[0]), {"id", "title", "done", "tags"})

                def test_json_empty(self):
                    rc, out = main(["list", "--format", "json"], db=str(Path(self.dir.name) / "none.json"),
                                   out=io.StringIO()), None
                    buf = io.StringIO()
                    main(["list", "--format", "json"], db=str(Path(self.dir.name) / "none.json"), out=buf)
                    self.assertEqual(json.loads(buf.getvalue()), [])

                def test_text_unchanged(self):
                    rc, out = self.run_cli("list", "--format", "text")
                    self.assertEqual(out, "[ ] 1 b task #x #y\\n[ ] 3 c\\n")
                    rc, out2 = self.run_cli("list")
                    self.assertEqual(out, out2)

                def test_bad_format(self):
                    with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
                        self.run_cli("list", "--format", "xml")
                    self.assertEqual(cm.exception.code, 2)


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "solution": {
        "todo/cli.py@patch": [
            ('''    ls.add_argument("--all", action="store_true", help="include completed tasks")''',
             '''    ls.add_argument("--all", action="store_true", help="include completed tasks")
    ls.add_argument("--format", choices=["text", "json"], default="text")'''),
            ('''        print(render_text(shown), file=out)''',
             '''        if args.format == "json":
            print(json.dumps([{"id": t.id, "title": t.title, "done": t.done, "tags": list(t.tags)} for t in shown]),
                  file=out)
        else:
            print(render_text(shown), file=out)'''),
            ("import argparse\n", "import argparse\nimport json\n"),
        ],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "py_rename_fetch_user", "category": "refactor",
    "issue": "Rename the function `fetch_usr` to `fetch_user` across the whole `crm` package and update every caller. "
             "For backwards compatibility `crm.api.fetch_usr` must keep working as a deprecated alias: it must emit a "
             "`DeprecationWarning` and forward all its arguments to `fetch_user`. The package must export "
             "`fetch_user` (and still export `fetch_usr`). Internal code must not call the deprecated alias. "
             "Tests: `python -m unittest -q`.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "crm/__init__.py": "from .api import fetch_usr\n\n__all__ = [\"fetch_usr\"]\n",
        "crm/db.py": d('''\
            USERS = {
                1: {"id": 1, "name": "Ada", "active": True, "plan": "pro"},
                2: {"id": 2, "name": "Linus", "active": False, "plan": "free"},
                3: {"id": 3, "name": "Grace", "active": True, "plan": "free"},
            }
            '''),
        "crm/api.py": d('''\
            from .db import USERS


            class NotFound(Exception):
                pass


            def fetch_usr(user_id: int, *, include_inactive: bool = False) -> dict:
                """Return a copy of the user record. Inactive users are hidden unless include_inactive is set."""
                user = USERS.get(user_id)
                if user is None or (not user["active"] and not include_inactive):
                    raise NotFound(user_id)
                return dict(user)
            '''),
        "crm/service.py": d('''\
            from .api import NotFound, fetch_usr


            def greeting(user_id: int) -> str:
                user = fetch_usr(user_id)
                return f"Hello {user['name']}!"


            def is_active(user_id: int) -> bool:
                try:
                    return fetch_usr(user_id, include_inactive=True)["active"]
                except NotFound:
                    return False
            '''),
        "crm/reports.py": d('''\
            from . import api


            def plan_report(ids) -> dict:
                """Count active users per plan."""
                counts = {}
                for uid in ids:
                    try:
                        user = api.fetch_usr(uid)
                    except api.NotFound:
                        continue
                    counts[user["plan"]] = counts.get(user["plan"], 0) + 1
                return counts
            '''),
        "tests/__init__.py": "",
        "tests/test_service.py": d('''\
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
            '''),
    },
    "hidden": {
        "tests/test_hidden_rename.py": d('''\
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
            '''),
    },
    "solution": {
        "crm/__init__.py": "from .api import fetch_user, fetch_usr\n\n__all__ = [\"fetch_user\", \"fetch_usr\"]\n",
        "crm/api.py": d('''\
            import warnings

            from .db import USERS


            class NotFound(Exception):
                pass


            def fetch_user(user_id: int, *, include_inactive: bool = False) -> dict:
                """Return a copy of the user record. Inactive users are hidden unless include_inactive is set."""
                user = USERS.get(user_id)
                if user is None or (not user["active"] and not include_inactive):
                    raise NotFound(user_id)
                return dict(user)


            def fetch_usr(*args, **kwargs) -> dict:
                """Deprecated alias of fetch_user."""
                warnings.warn("fetch_usr is deprecated, use fetch_user", DeprecationWarning, stacklevel=2)
                return fetch_user(*args, **kwargs)
            '''),
        "crm/service.py@patch": [("fetch_usr", "fetch_user")],
        "crm/reports.py@patch": [("fetch_usr", "fetch_user")],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "py_stacktrace_duration", "category": "stack trace",
    "issue": d("""\
        Production crashed at startup with the trace below. The job config contained `every: "1h30m"`.
        Find the root cause and fix it. `parse_duration` must accept everything its docstring promises and must
        raise `ValueError` (never another exception type) for invalid input. Tests: `python -m unittest -q`.

        ```
        Traceback (most recent call last):
          File "/srv/app/run.py", line 12, in <module>
            sched = Scheduler(load_jobs(CONFIG))
          File "/srv/app/jobsched/config.py", line 9, in load_jobs
            jobs.append(Job(name=item["name"], every=parse_duration(item["every"])))
          File "/srv/app/jobsched/durations.py", line 14, in parse_duration
            return int(m.group(1)) * _UNITS[m.group(2)]
        AttributeError: 'NoneType' object has no attribute 'group'
        ```
        """),
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "jobsched/__init__.py": "",
        "jobsched/durations.py": d('''\
            import re

            _UNITS = {"s": 1, "m": 60, "h": 3600, "d": 86400}
            _RE = re.compile(r"(\\d+)([smhd])")


            def parse_duration(text: str) -> int:
                """Parse a duration into seconds.

                Accepts '90s', '15m', '2h', '1d' and combinations of them such as '1h30m' or '2d 4h' (spaces between
                parts are allowed). Units are case-insensitive. Raises ValueError on invalid input."""
                m = _RE.fullmatch(text.strip())
                return int(m.group(1)) * _UNITS[m.group(2)]
            '''),
        "jobsched/jobs.py": d('''\
            from dataclasses import dataclass


            @dataclass
            class Job:
                name: str
                every: int          # seconds
                last_run: float = 0.0

                def due(self, now: float) -> bool:
                    return now - self.last_run >= self.every
            '''),
        "jobsched/config.py": d('''\
            from .durations import parse_duration
            from .jobs import Job


            def load_jobs(config: list) -> list:
                """config: list of {"name": str, "every": duration string}."""
                jobs = []
                for item in config:
                    jobs.append(Job(name=item["name"], every=parse_duration(item["every"])))
                return jobs
            '''),
        "jobsched/scheduler.py": d('''\
            class Scheduler:
                def __init__(self, jobs):
                    self.jobs = list(jobs)

                def run_due(self, now: float, runner) -> list:
                    ran = []
                    for job in self.jobs:
                        if job.due(now):
                            runner(job)
                            job.last_run = now
                            ran.append(job.name)
                    return ran
            '''),
        "tests/__init__.py": "",
        "tests/test_sched.py": d('''\
            import unittest

            from jobsched.config import load_jobs
            from jobsched.durations import parse_duration
            from jobsched.scheduler import Scheduler


            class SchedTest(unittest.TestCase):
                def test_simple(self):
                    self.assertEqual(parse_duration("90s"), 90)
                    self.assertEqual(parse_duration("2h"), 7200)

                def test_scheduler(self):
                    s = Scheduler(load_jobs([{"name": "a", "every": "10s"}, {"name": "b", "every": "1m"}]))
                    self.assertEqual(s.run_due(60, lambda j: None), ["a", "b"])
                    self.assertEqual(s.run_due(75, lambda j: None), ["a"])


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_duration.py": d('''\
            import unittest

            from jobsched.config import load_jobs
            from jobsched.durations import parse_duration


            class HiddenDuration(unittest.TestCase):
                def test_combinations(self):
                    self.assertEqual(parse_duration("1h30m"), 5400)
                    self.assertEqual(parse_duration("2d 4h"), 187200)
                    self.assertEqual(parse_duration("1d2h3m4s"), 93784)
                    self.assertEqual(parse_duration("  2h "), 7200)
                    self.assertEqual(parse_duration("0s"), 0)

                def test_case_insensitive(self):
                    self.assertEqual(parse_duration("15M"), 900)
                    self.assertEqual(parse_duration("1H30M"), 5400)

                def test_invalid_raise_value_error(self):
                    for bad in ["", "   ", "h", "10", "10x", "abc", "1h-30m", "h1", "1.5h", "-5m"]:
                        with self.assertRaises(ValueError, msg=repr(bad)):
                            parse_duration(bad)

                def test_config_from_trace(self):
                    jobs = load_jobs([{"name": "sync", "every": "1h30m"}])
                    self.assertEqual(jobs[0].every, 5400)


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "solution": {
        "jobsched/durations.py": d('''\
            import re

            _UNITS = {"s": 1, "m": 60, "h": 3600, "d": 86400}
            _PART = re.compile(r"\\s*(\\d+)([smhd])", re.IGNORECASE)


            def parse_duration(text: str) -> int:
                """Parse a duration into seconds.

                Accepts '90s', '15m', '2h', '1d' and combinations of them such as '1h30m' or '2d 4h' (spaces between
                parts are allowed). Units are case-insensitive. Raises ValueError on invalid input."""
                s = text.strip()
                if not s:
                    raise ValueError("empty duration")
                pos, total = 0, 0
                while pos < len(s):
                    m = _PART.match(s, pos)
                    if not m:
                        raise ValueError(f"invalid duration {text!r}")
                    total += int(m.group(1)) * _UNITS[m.group(2).lower()]
                    pos = m.end()
                return total
            '''),
    },
})
