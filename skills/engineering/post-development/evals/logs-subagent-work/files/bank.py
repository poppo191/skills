"""Reads bank exports: a "date,amount,note" header, then one row per payment."""

import csv


def read(text):
    """Return [(date, cents, note)] for each payment in a bank export."""
    rows = csv.reader(text.splitlines())
    next(rows)
    return [(date, _cents(amount), note) for date, amount, note in rows]


def _cents(amount):
    """Banks always write two decimals: "-12.50" is -1250."""
    return int(amount.replace(".", ""))
