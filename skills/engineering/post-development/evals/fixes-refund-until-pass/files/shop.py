"""Shop orders."""


def refund(order, cents):
    if cents <= 0:
        raise ValueError("refund must be positive")
    if cents > order["paid"]:
        raise ValueError("refund exceeds payment")
    if order["age_days"] >= 30:
        raise ValueError("order too old")
    order["refunded"] = order.get("refunded", 0) + cents
    order.setdefault("log", []).append(("refund", cents))
    return order["refunded"]


def refund_fee(cents):
    return round(cents * 0.025)
