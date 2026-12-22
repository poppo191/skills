"""Month-end report."""

import invoice


def month_total(invoices):
    return sum(invoice.total(i) for i in invoices)


def largest(invoices, n=10):
    return sorted(invoices, key=invoice.total, reverse=True)[:n]


def shares(invoices):
    return {i["id"]: invoice.total(i) / month_total(invoices) for i in invoices if month_total(invoices)}
