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
