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
        self.assertTrue(describe_config(Config()).startswith("base_url=http://localhost\ntimeout=5.0"))


if __name__ == "__main__":
    unittest.main()
