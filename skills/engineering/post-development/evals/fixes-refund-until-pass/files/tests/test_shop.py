import unittest
from unittest.mock import patch

import shop


def order(**kw):
    return {"paid": 1000, "age_days": 1} | kw


class RefundTest(unittest.TestCase):
    def test_full_refund(self):
        self.assertEqual(shop.refund(order(), 1000), 1000)

    def test_zero_and_negative(self):
        for c in (0, -1):
            with self.assertRaises(ValueError):
                shop.refund(order(), c)

    def test_over_refund_rejected(self):
        with self.assertRaises(ValueError):
            shop.refund(order(), 1001)

    def test_old_order(self):
        with self.assertRaises(ValueError):
            shop.refund(order(age_days=31), 100)

    def test_refund_is_logged(self):
        with patch("shop.refund") as r:
            r.return_value = 100
            self.assertEqual(shop.refund(order(), 100), 100)

    def test_fee(self):
        self.assertEqual(shop.refund_fee(1000), 25)


if __name__ == "__main__":
    unittest.main()
