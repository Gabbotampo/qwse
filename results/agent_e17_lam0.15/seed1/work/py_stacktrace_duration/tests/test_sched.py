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
