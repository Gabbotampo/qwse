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
                         "base_url=http://localhost\ntimeout=5.0\nretries=4")


if __name__ == "__main__":
    unittest.main()
