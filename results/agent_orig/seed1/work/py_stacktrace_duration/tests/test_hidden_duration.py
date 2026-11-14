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
