"""Totals over ledger entries: (date, cents, note)."""


def total(entries):
    return sum(cents for _, cents, _ in entries)
