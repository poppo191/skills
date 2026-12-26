import unittest

import bank


class ReadTest(unittest.TestCase):
    def test_comma_export(self):
        text = "date,amount,note\n2026-11-03,12.50,rent\n2026-11-04,-3.05,fee\n"
        self.assertEqual(bank.read(text), [("2026-11-03", 1250, "rent"), ("2026-11-04", -305, "fee")])
