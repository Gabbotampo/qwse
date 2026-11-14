"""agent-v1 tasks, part B (Python)."""
from textwrap import dedent as d

TASKS = []

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "py_circular_import", "category": "dependencies",
    "issue": "Importing the `shop` modules fails with an ImportError about a partially initialized module, so the "
             "test suite (`python -m unittest -q`) cannot even start. Fix the dependency problem without changing "
             "behaviour. Every module of the package must be importable on its own and in any order, and "
             "`shop.models.VAT` must stay available for existing callers.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "shop/__init__.py": "",
        "shop/models.py": d('''\
            from dataclasses import dataclass

            from shop.pricing import price_with_vat

            VAT = 22  # percent


            @dataclass
            class Product:
                name: str
                net_cents: int

                def gross(self) -> int:
                    return price_with_vat(self.net_cents)
            '''),
        "shop/pricing.py": d('''\
            from shop.models import VAT, Product


            def price_with_vat(net_cents: int) -> int:
                return (net_cents * (100 + VAT) + 50) // 100


            def cheapest(products: list) -> Product:
                if not products:
                    raise ValueError("no products")
                return min(products, key=lambda p: (p.net_cents, p.name))
            '''),
        "shop/cart.py": d('''\
            from shop.models import Product
            from shop.pricing import cheapest, price_with_vat


            class Cart:
                def __init__(self):
                    self.items = []

                def add(self, product: Product, qty: int = 1) -> None:
                    self.items.append((product, qty))

                def total_gross(self) -> int:
                    return sum(price_with_vat(p.net_cents * q) for p, q in self.items)

                def cheapest_item(self) -> Product:
                    return cheapest([p for p, _ in self.items])
            '''),
        "tests/__init__.py": "",
        "tests/test_shop.py": d('''\
            import unittest

            from shop.cart import Cart
            from shop.models import Product


            class ShopTest(unittest.TestCase):
                def test_gross(self):
                    self.assertEqual(Product("pen", 1000).gross(), 1220)

                def test_cart(self):
                    c = Cart()
                    c.add(Product("pen", 1000), 2)
                    c.add(Product("ink", 250))
                    self.assertEqual(c.total_gross(), 2440 + 305)
                    self.assertEqual(c.cheapest_item().name, "ink")


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_imports.py": d('''\
            import subprocess
            import sys
            import unittest
            from pathlib import Path

            ROOT = Path(__file__).resolve().parents[1]
            ORDERS = [["shop.models"], ["shop.pricing"], ["shop.cart"], ["shop.pricing", "shop.models"],
                      ["shop.cart", "shop.pricing", "shop.models"]]


            class HiddenImports(unittest.TestCase):
                def test_import_orders(self):
                    for order in ORDERS:
                        code = "; ".join(f"import {m}" for m in order)
                        p = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
                        self.assertEqual(p.returncode, 0, f"{order}: {p.stderr[-500:]}")

                def test_behaviour(self):
                    code = ("import shop.pricing as pr, shop.models as m; "
                            "assert m.VAT == 22; assert pr.price_with_vat(1000) == 1220; assert pr.price_with_vat(5) == 6; "
                            "assert pr.cheapest([m.Product('b', 5), m.Product('a', 5)]).name == 'a'; "
                            "assert m.Product('x', 999).gross() == 1219")
                    p = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True)
                    self.assertEqual(p.returncode, 0, p.stderr[-500:])


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "solution": {
        "shop/constants.py": "VAT = 22  # percent\n",
        "shop/models.py": d('''\
            from dataclasses import dataclass

            from shop.constants import VAT  # noqa: F401  (re-exported for existing callers)
            from shop.pricing import price_with_vat


            @dataclass
            class Product:
                name: str
                net_cents: int

                def gross(self) -> int:
                    return price_with_vat(self.net_cents)
            '''),
        "shop/pricing.py": d('''\
            from shop.constants import VAT


            def price_with_vat(net_cents: int) -> int:
                return (net_cents * (100 + VAT) + 50) // 100


            def cheapest(products: list):
                if not products:
                    raise ValueError("no products")
                return min(products, key=lambda p: (p.net_cents, p.name))
            '''),
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "py_api_change_callers", "category": "failing tests",
    "issue": "Version 2 of the `geo` package changed the signature of `haversine` (see CHANGELOG.md). Since then "
             "several tests fail. Fix the code so that all tests pass. Do not change the new signature of `haversine`. "
             "Tests: `python -m unittest -q`.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "CHANGELOG.md": d("""\
            # Changelog

            ## 2.0.0
            - `geo.distance.haversine` now takes two `Point` objects: `haversine(p1, p2)` instead of
              `haversine(lat1, lon1, lat2, lon2)`. Returns kilometres as before.
            """),
        "geo/__init__.py": "",
        "geo/point.py": d('''\
            from dataclasses import dataclass


            @dataclass(frozen=True)
            class Point:
                lat: float
                lon: float
                name: str = ""
            '''),
        "geo/distance.py": d('''\
            import math

            from .point import Point

            EARTH_RADIUS_KM = 6371.0


            def haversine(p1: Point, p2: Point) -> float:
                """Great-circle distance in kilometres."""
                phi1, phi2 = math.radians(p1.lat), math.radians(p2.lat)
                dphi = phi2 - phi1
                dl = math.radians(p2.lon - p1.lon)
                a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dl / 2) ** 2
                return 2 * EARTH_RADIUS_KM * math.asin(math.sqrt(a))
            '''),
        "geo/route.py": d('''\
            from .distance import haversine


            def route_length(points) -> float:
                """Total length in km of the path through the points, in order."""
                total = 0.0
                for a, b in zip(points, points[1:]):
                    total += haversine(a.lat, a.lon, b.lat, b.lon)
                return total


            def longest_leg(points):
                """(index, km) of the longest leg; index i is the leg from points[i] to points[i + 1]."""
                legs = [haversine(a.lat, a.lon, b.lat, b.lon) for a, b in zip(points, points[1:])]
                if not legs:
                    raise ValueError("need at least two points")
                i = max(range(len(legs)), key=legs.__getitem__)
                return i, legs[i]
            '''),
        "geo/nearby.py": d('''\
            from . import distance


            def nearest(origin, candidates):
                if not candidates:
                    return None
                return min(candidates, key=lambda c: distance.haversine(origin.lat, origin.lon, c.lat, c.lon))


            def within(origin, candidates, km: float) -> list:
                """Candidates at most km away from origin, nearest first."""
                pairs = [(distance.haversine(origin.lat, origin.lon, c.lat, c.lon), c) for c in candidates]
                return [c for dist, c in sorted(pairs, key=lambda x: x[0]) if dist <= km]
            '''),
        "tests/__init__.py": "",
        "tests/test_geo.py": d('''\
            import unittest

            from geo.distance import haversine
            from geo.nearby import nearest, within
            from geo.point import Point
            from geo.route import route_length

            ROME = Point(41.9028, 12.4964, "Rome")
            MILAN = Point(45.4642, 9.19, "Milan")
            NAPLES = Point(40.8518, 14.2681, "Naples")


            class GeoTest(unittest.TestCase):
                def test_haversine(self):
                    self.assertAlmostEqual(haversine(ROME, MILAN), 477.0, delta=2)

                def test_route(self):
                    self.assertAlmostEqual(route_length([MILAN, ROME, NAPLES]), 477 + 189, delta=4)

                def test_nearest(self):
                    self.assertEqual(nearest(ROME, [MILAN, NAPLES]).name, "Naples")
                    self.assertEqual([p.name for p in within(ROME, [MILAN, NAPLES], 500)], ["Naples", "Milan"])


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_geo.py": d('''\
            import inspect
            import unittest

            from geo.distance import haversine
            from geo.nearby import nearest, within
            from geo.point import Point
            from geo.route import longest_leg, route_length

            A, B, C = Point(0, 0, "a"), Point(0, 1, "b"), Point(0, 3, "c")


            class HiddenGeo(unittest.TestCase):
                def test_signature_kept(self):
                    self.assertEqual(len(inspect.signature(haversine).parameters), 2)
                    self.assertAlmostEqual(haversine(A, B), 111.19, delta=0.1)

                def test_route_and_leg(self):
                    self.assertAlmostEqual(route_length([A, B, C]), 3 * 111.19, delta=0.3)
                    self.assertEqual(route_length([A]), 0.0)
                    i, km = longest_leg([A, B, C])
                    self.assertEqual(i, 1)
                    self.assertAlmostEqual(km, 2 * 111.19, delta=0.2)
                    with self.assertRaises(ValueError):
                        longest_leg([A])

                def test_nearby(self):
                    self.assertIsNone(nearest(A, []))
                    self.assertEqual(nearest(C, [A, B]).name, "b")
                    self.assertEqual([p.name for p in within(A, [C, B], 150)], ["b"])
                    self.assertEqual([p.name for p in within(A, [C, B], 1000)], ["b", "c"])


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "solution": {
        "geo/route.py@patch": [("haversine(a.lat, a.lon, b.lat, b.lon)", "haversine(a, b)")],
        "geo/nearby.py@patch": [("distance.haversine(origin.lat, origin.lon, c.lat, c.lon)", "distance.haversine(origin, c)")],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "py_config_retries", "category": "coordinated change",
    "issue": "The HTTP client always makes 3 attempts in total (hard-coded). Make the number of retries configurable: "
             "add a `retries` setting to `Config` meaning the number of extra attempts after the first one, default 2 "
             "(so the default behaviour does not change). It must be read from the environment variable "
             "`APP_RETRIES` by `load_config` and validated like the other settings (an integer >= 0, otherwise "
             "`ValueError`). The client must use it, and `describe_config` must show it as a `retries=<n>` line "
             "after the existing lines. Tests: `python -m unittest -q`.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "app/__init__.py": "",
        "app/config.py": d('''\
            import os
            from dataclasses import dataclass


            @dataclass
            class Config:
                base_url: str = "http://localhost"
                timeout: float = 5.0


            def load_config(env=None) -> Config:
                env = os.environ if env is None else env
                cfg = Config()
                if "APP_BASE_URL" in env:
                    cfg.base_url = env["APP_BASE_URL"].rstrip("/")
                if "APP_TIMEOUT" in env:
                    try:
                        cfg.timeout = float(env["APP_TIMEOUT"])
                    except ValueError:
                        raise ValueError("APP_TIMEOUT must be a number") from None
                    if cfg.timeout <= 0:
                        raise ValueError("APP_TIMEOUT must be positive")
                return cfg
            '''),
        "app/http_client.py": d('''\
            class Client:
                """Tiny HTTP client; `transport(url, timeout)` does the real I/O and may raise ConnectionError."""

                def __init__(self, config, transport):
                    self.config = config
                    self.transport = transport
                    self.attempts = 0

                def get(self, path: str) -> str:
                    url = f"{self.config.base_url}/{path.lstrip('/')}"
                    last = None
                    for _ in range(3):
                        self.attempts += 1
                        try:
                            return self.transport(url, self.config.timeout)
                        except ConnectionError as exc:
                            last = exc
                    raise ConnectionError(f"giving up on {url}") from last
            '''),
        "app/cli.py": d('''\
            from .config import load_config


            def describe_config(cfg) -> str:
                return "\\n".join([f"base_url={cfg.base_url}", f"timeout={cfg.timeout}"])


            if __name__ == "__main__":
                print(describe_config(load_config()))
            '''),
        "tests/__init__.py": "",
        "tests/test_app.py": d('''\
            import unittest

            from app.cli import describe_config
            from app.config import Config, load_config
            from app.http_client import Client


            def flaky(fail_times):
                calls = {"n": 0}

                def transport(url, timeout):
                    calls["n"] += 1
                    if calls["n"] <= fail_times:
                        raise ConnectionError("down")
                    return f"ok {url}"
                return transport


            class AppTest(unittest.TestCase):
                def test_load(self):
                    cfg = load_config({"APP_BASE_URL": "http://x/", "APP_TIMEOUT": "2.5"})
                    self.assertEqual((cfg.base_url, cfg.timeout), ("http://x", 2.5))
                    with self.assertRaises(ValueError):
                        load_config({"APP_TIMEOUT": "fast"})

                def test_client_default(self):
                    c = Client(Config(), flaky(2))
                    self.assertEqual(c.get("/a"), "ok http://localhost/a")
                    c = Client(Config(), flaky(3))
                    with self.assertRaises(ConnectionError):
                        c.get("a")
                    self.assertEqual(c.attempts, 3)

                def test_describe(self):
                    self.assertTrue(describe_config(Config()).startswith("base_url=http://localhost\\ntimeout=5.0"))


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_retries.py": d('''\
            import unittest

            from app.cli import describe_config
            from app.config import Config, load_config
            from app.http_client import Client


            def always_down(url, timeout):
                raise ConnectionError("down")


            class HiddenRetries(unittest.TestCase):
                def test_default(self):
                    self.assertEqual(Config().retries, 2)
                    self.assertEqual(load_config({}).retries, 2)

                def test_env(self):
                    self.assertEqual(load_config({"APP_RETRIES": "5"}).retries, 5)
                    self.assertEqual(load_config({"APP_RETRIES": "0"}).retries, 0)
                    for bad in ("-1", "x", "2.5", ""):
                        with self.assertRaises(ValueError, msg=bad):
                            load_config({"APP_RETRIES": bad})

                def test_client_uses_it(self):
                    for retries, attempts in ((0, 1), (2, 3), (5, 6)):
                        c = Client(Config(retries=retries), always_down)
                        with self.assertRaises(ConnectionError):
                            c.get("x")
                        self.assertEqual(c.attempts, attempts)

                def test_describe(self):
                    self.assertEqual(describe_config(Config(retries=4)),
                                     "base_url=http://localhost\\ntimeout=5.0\\nretries=4")


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "solution": {
        "app/config.py@patch": [
            ("    timeout: float = 5.0\n", "    timeout: float = 5.0\n    retries: int = 2\n"),
            ("        if cfg.timeout <= 0:\n            raise ValueError(\"APP_TIMEOUT must be positive\")\n",
             "        if cfg.timeout <= 0:\n            raise ValueError(\"APP_TIMEOUT must be positive\")\n"
             "    if \"APP_RETRIES\" in env:\n        try:\n            cfg.retries = int(env[\"APP_RETRIES\"])\n"
             "        except ValueError:\n            raise ValueError(\"APP_RETRIES must be an integer\") from None\n"
             "        if cfg.retries < 0:\n            raise ValueError(\"APP_RETRIES must be >= 0\")\n"),
        ],
        "app/http_client.py@patch": [("for _ in range(3):", "for _ in range(self.config.retries + 1):")],
        "app/cli.py@patch": [('f"timeout={cfg.timeout}"]', 'f"timeout={cfg.timeout}", f"retries={cfg.retries}"]')],
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "py_perf_aggregate", "category": "performance debugging",
    "issue": "`logstats` works on small files but the nightly report never finishes on production logs (about a "
             "million lines with tens of thousands of distinct messages). Find why and fix it. Results must stay "
             "exactly the same (same order, same tie-breaking). Tests: `python -m unittest -q`.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "logstats/__init__.py": "",
        "logstats/parse.py": d('''\
            from collections import namedtuple

            Record = namedtuple("Record", "ts level msg")
            LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR")


            def parse_line(line: str):
                """'2026-01-01T10:00:00 INFO message text' -> Record, or None for malformed lines."""
                parts = line.rstrip("\\n").split(" ", 2)
                if len(parts) != 3 or parts[1] not in LEVELS:
                    return None
                return Record(*parts)


            def parse_lines(lines):
                return [r for r in map(parse_line, lines) if r is not None]
            '''),
        "logstats/aggregate.py": d('''\
            def unique_messages(records) -> list:
                """Distinct messages in order of first appearance."""
                seen = []
                for r in records:
                    if r.msg not in seen:
                        seen.append(r.msg)
                return seen


            def count_by_level(records) -> dict:
                levels, counts = [], []
                for r in records:
                    if r.level in levels:
                        counts[levels.index(r.level)] += 1
                    else:
                        levels.append(r.level)
                        counts.append(1)
                return dict(zip(levels, counts))


            def top_messages(records, n: int) -> list:
                """The n most frequent messages as (msg, count), most frequent first, ties by message text."""
                counted = [(m, sum(1 for r in records if r.msg == m)) for m in unique_messages(records)]
                counted.sort(key=lambda x: (-x[1], x[0]))
                return counted[:n]
            '''),
        "logstats/report.py": d('''\
            from .aggregate import count_by_level, top_messages, unique_messages
            from .parse import parse_lines


            def build_report(lines, top: int = 3) -> dict:
                records = parse_lines(lines)
                return {"records": len(records), "distinct": len(unique_messages(records)),
                        "levels": count_by_level(records), "top": top_messages(records, top)}
            '''),
        "tests/__init__.py": "",
        "tests/test_report.py": d('''\
            import unittest

            from logstats.report import build_report

            LINES = """2026-01-01T10:00:00 INFO started
            2026-01-01T10:00:01 ERROR disk full
            2026-01-01T10:00:02 INFO started
            garbage line
            2026-01-01T10:00:03 WARNING slow
            2026-01-01T10:00:04 ERROR disk full
            2026-01-01T10:00:05 INFO a
            """.splitlines()


            class ReportTest(unittest.TestCase):
                def test_report(self):
                    r = build_report(LINES)
                    self.assertEqual(r["records"], 6)
                    self.assertEqual(r["distinct"], 4)
                    self.assertEqual(r["levels"], {"INFO": 3, "ERROR": 2, "WARNING": 1})
                    self.assertEqual(r["top"], [("disk full", 2), ("started", 2), ("a", 1)])


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_perf.py": d('''\
            import random
            import time
            import unittest

            from logstats.aggregate import count_by_level, top_messages, unique_messages
            from logstats.parse import Record
            from logstats.report import build_report


            def make(n, distinct, seed=7):
                rnd = random.Random(seed)
                levels = ["INFO", "ERROR", "WARNING", "DEBUG"]
                return [Record("t", levels[rnd.randrange(4)], f"msg {rnd.randrange(distinct)}") for _ in range(n)]


            def slow_top(records, n):
                counts = {}
                for r in records:
                    counts[r.msg] = counts.get(r.msg, 0) + 1
                return sorted(counts.items(), key=lambda x: (-x[1], x[0]))[:n]


            class HiddenPerf(unittest.TestCase):
                def test_same_results(self):
                    recs = make(3000, 400)
                    first = []
                    for r in recs:
                        if r.msg not in first:
                            first.append(r.msg)
                    self.assertEqual(unique_messages(recs), first)
                    self.assertEqual(top_messages(recs, 15), slow_top(recs, 15))
                    lv = count_by_level(recs)
                    self.assertEqual(list(lv), list(dict.fromkeys(r.level for r in recs)))
                    self.assertEqual(sum(lv.values()), 3000)

                def test_fast_enough(self):
                    recs = make(300_000, 60_000)
                    t = time.perf_counter()
                    unique_messages(recs)
                    top_messages(recs, 10)
                    count_by_level(recs)
                    self.assertLess(time.perf_counter() - t, 8.0)

                def test_report_lines(self):
                    lines = [f"2026-01-01T00:00:00 INFO m{i % 50000}" for i in range(200_000)]
                    t = time.perf_counter()
                    r = build_report(lines, top=2)
                    self.assertLess(time.perf_counter() - t, 8.0)
                    self.assertEqual(r["distinct"], 50000)
                    self.assertEqual(r["top"], [("m0", 4), ("m1", 4)])


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "solution": {
        "logstats/aggregate.py": d('''\
            def unique_messages(records) -> list:
                """Distinct messages in order of first appearance."""
                return list(dict.fromkeys(r.msg for r in records))


            def count_by_level(records) -> dict:
                counts = {}
                for r in records:
                    counts[r.level] = counts.get(r.level, 0) + 1
                return counts


            def top_messages(records, n: int) -> list:
                """The n most frequent messages as (msg, count), most frequent first, ties by message text."""
                counts = {}
                for r in records:
                    counts[r.msg] = counts.get(r.msg, 0) + 1
                counted = sorted(counts.items(), key=lambda x: (-x[1], x[0]))
                return counted[:n]
            '''),
    },
})

# ---------------------------------------------------------------------------------------------------------------
TASKS.append({
    "id": "py_explore_audit", "category": "repository understanding",
    "issue": "Question about this repository (no code change needed): when a user account is deleted with "
             "`accounts.users.delete_user`, which function calls `AUDIT.write`, and with which event name? Create a "
             "file `ANSWER.txt` in the repository root with exactly two lines: first the function as "
             "`package.module.function` (for example `accounts.foo.bar`), then the event name exactly as written in "
             "the audit log.",
    "test_cmd": "python -m unittest -q",
    "grade_cmd": "python -m unittest -q",
    "repo": {
        "accounts/__init__.py": "from . import hooks  # noqa: F401  (registers event handlers)\n",
        "accounts/constants.py": d('''\
            PREFIX = "acct"
            USER_CREATED = f"{PREFIX}.user.created"
            USER_REMOVED = f"{PREFIX}.user.removed"
            ADMIN_PURGE = "ADMIN_PURGE"
            '''),
        "accounts/events.py": d('''\
            from collections import defaultdict

            _subscribers = defaultdict(list)


            def subscribe(name):
                def deco(fn):
                    _subscribers[name].append(fn)
                    return fn
                return deco


            def publish(name, payload) -> int:
                for fn in list(_subscribers[name]):
                    fn(payload)
                return len(_subscribers[name])
            '''),
        "accounts/audit.py": d('''\
            class AuditLog:
                def __init__(self):
                    self.entries = []

                def write(self, event: str, subject) -> None:
                    self.entries.append((event, subject))


            AUDIT = AuditLog()
            '''),
        "accounts/hooks.py": d('''\
            from .audit import AUDIT
            from .constants import USER_CREATED, USER_REMOVED
            from .events import subscribe

            _NAMES = {"created": "ACCT_OPENED", "removed": "ACCT_CLOSED", "renamed": "ACCT_RENAMED"}


            def _event_for(kind: str) -> str:
                return _NAMES[kind]


            @subscribe(USER_CREATED)
            def on_user_created(payload):
                AUDIT.write(_event_for("created"), payload["id"])


            @subscribe(USER_REMOVED)
            def on_user_removed(payload):
                if payload.get("soft"):
                    return
                AUDIT.write(_event_for("removed"), payload["id"])
            '''),
        "accounts/users.py": d('''\
            import logging

            from . import events
            from .constants import USER_CREATED, USER_REMOVED

            log = logging.getLogger(__name__)


            def create_user(store: dict, user_id: int, email: str) -> None:
                store[user_id] = {"email": email}
                events.publish(USER_CREATED, {"id": user_id})


            def delete_user(store: dict, user_id: int) -> None:
                user = store.pop(user_id)
                log.info("user deleted: %s", user_id)
                events.publish(USER_REMOVED, {"id": user_id, "email": user["email"]})
            '''),
        "accounts/admin.py": d('''\
            from .audit import AUDIT
            from .constants import ADMIN_PURGE
            from .users import delete_user


            def purge_user(store: dict, user_id: int, admin: str) -> None:
                """Hard delete requested by an administrator."""
                delete_user(store, user_id)
                AUDIT.write(ADMIN_PURGE, f"{admin}:{user_id}")
            '''),
        "tests/__init__.py": "",
        "tests/test_accounts.py": d('''\
            import unittest

            import accounts  # noqa: F401
            from accounts.audit import AUDIT
            from accounts.users import create_user


            class AccountsTest(unittest.TestCase):
                def test_create_is_audited(self):
                    store = {}
                    create_user(store, 7, "a@b.c")
                    self.assertIn(("ACCT_OPENED", 7), AUDIT.entries)


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "hidden": {
        "tests/test_hidden_answer.py": d('''\
            import unittest
            from pathlib import Path

            ROOT = Path(__file__).resolve().parents[1]


            class HiddenAnswer(unittest.TestCase):
                def test_answer(self):
                    lines = [l.strip().strip("`").strip() for l in (ROOT / "ANSWER.txt").read_text().splitlines() if l.strip()]
                    self.assertEqual(len(lines), 2, lines)
                    self.assertEqual(lines[0].removesuffix("()"), "accounts.hooks.on_user_removed")
                    self.assertEqual(lines[1].strip('"\\''), "ACCT_CLOSED")


            if __name__ == "__main__":
                unittest.main()
            '''),
    },
    "solution": {"ANSWER.txt": "accounts.hooks.on_user_removed\nACCT_CLOSED\n"},
})
