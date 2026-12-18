# Spec: order refunds
1. `refund(order, cents)` refunds part or all of a paid order and returns the order's new refunded total.
2. Several partial refunds are allowed, but their total must never exceed what was paid: raise `ValueError`.
3. A refund of zero or a negative amount raises `ValueError`.
4. Orders more than 30 days old cannot be refunded: raise `ValueError`. Day 30 itself is still allowed.
5. Every successful refund is written to `order["log"]` as `("refund", cents)`.
6. `refund_fee(cents)` returns the 2.5% fee in cents, rounded half up.
7. Cancelled orders (`order["status"] == "cancelled"`) cannot be refunded: raise `ValueError`.
