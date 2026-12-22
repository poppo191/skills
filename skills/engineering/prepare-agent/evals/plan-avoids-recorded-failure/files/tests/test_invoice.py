import unittest

import invoice


class TotalTest(unittest.TestCase):
    def test_total_sums_lines(self):
        inv = {"id": "a", "lines": [{"qty": 2, "cents": 150}, {"qty": 1, "cents": 99}]}
        self.assertEqual(invoice.total(inv), 399)
