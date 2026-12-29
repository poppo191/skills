import unittest

from export import to_csv
from ledger import total


class Books(unittest.TestCase):
    def test_total(self):
        self.assertEqual(total([("2026-01-02", 500, "a"), ("2026-01-03", -200, "b")]), 300)

    def test_csv(self):
        self.assertEqual(to_csv([("2026-01-02", 500, "a")]), "date,cents,note\n2026-01-02,500,a\n")


if __name__ == "__main__":
    unittest.main()
