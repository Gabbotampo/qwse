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
