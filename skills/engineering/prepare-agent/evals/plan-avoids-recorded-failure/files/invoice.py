"""Invoices. An invoice is a dict: {"id": str, "lines": [{"qty": int, "cents": int}]}."""


def total(invoice):
    return sum(line["qty"] * line["cents"] for line in invoice["lines"])
