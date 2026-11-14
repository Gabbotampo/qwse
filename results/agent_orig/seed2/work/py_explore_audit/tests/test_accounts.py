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
