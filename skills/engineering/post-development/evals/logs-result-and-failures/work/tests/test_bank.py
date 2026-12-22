import unittest

import bank

PAYMENTS = [("2026-11-03", 1250, "rent"), ("2026-11-04", -305, "fee")]


class ReadTest(unittest.TestCase):
    def test_comma_export(self):
        text = "date,amount,note\n2026-11-03,12.50,rent\n2026-11-04,-3.05,fee\n"
        self.assertEqual(bank.read(text), PAYMENTS)

    def test_semicolon_export_with_decimal_commas(self):
        text = "date;amount;note\n2026-11-03;12,50;rent\n2026-11-04;-3,05;fee\n"
        self.assertEqual(bank.read(text), PAYMENTS)

    def test_note_may_hold_the_other_delimiter(self):
        text = "date;amount;note\n2026-11-03;12,50;rent, november, flat 2\n"
        self.assertEqual(bank.read(text), [("2026-11-03", 1250, "rent, november, flat 2")])

    def test_other_header_is_refused(self):
        for text in ("", "when|how much|why\n", "date;amount\n"):
            with self.assertRaises(ValueError):
                bank.read(text)
