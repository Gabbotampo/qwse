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
        self.assertEqual(out, "[ ] 1 b task #x #y\n[ ] 3 c\n")
        rc, out2 = self.run_cli("list")
        self.assertEqual(out, out2)

    def test_bad_format(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as cm:
            self.run_cli("list", "--format", "xml")
        self.assertEqual(cm.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
