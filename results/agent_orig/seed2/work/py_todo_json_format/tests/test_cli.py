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
        self.assertEqual(out, "[ ] 1 buy milk #home\n")
        rc, out = self.run_cli("list", "--all")
        self.assertEqual(out, "[ ] 1 buy milk #home\n[x] 2 write report\n")


if __name__ == "__main__":
    unittest.main()
