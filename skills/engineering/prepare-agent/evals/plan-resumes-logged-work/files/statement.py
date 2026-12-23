"""Customer statements. A customer is a dict: {"id": int, "name": str}."""


def path(customer, month):
    return f"out/{customer['name']}-{month}.txt"
