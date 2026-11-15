import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class HiddenAnswer(unittest.TestCase):
    def test_answer(self):
        lines = [l.strip().strip("`").strip() for l in (ROOT / "ANSWER.txt").read_text().splitlines() if l.strip()]
        self.assertEqual(len(lines), 2, lines)
        self.assertEqual(lines[0].removesuffix("()"), "accounts.hooks.on_user_removed")
        self.assertEqual(lines[1].strip('"\''), "ACCT_CLOSED")


if __name__ == "__main__":
    unittest.main()
