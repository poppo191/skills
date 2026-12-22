"""Reads bank exports: a date, amount, note header, then one row per payment."""

import csv

HEADER = ["date", "amount", "note"]


def read(text):
    """Return [(date, cents, note)] for each payment in a comma or semicolon bank export."""
    lines = text.splitlines()
    rows = csv.reader(lines, delimiter=_delimiter(lines[0] if lines else ""))
    next(rows)
    return [(date, _cents(amount), note) for date, amount, note in rows]


def _delimiter(header):
    for delimiter in ",;":
        if header.split(delimiter) == HEADER:
            return delimiter
    raise ValueError(f"not a bank export, header is {header!r}")


def _cents(amount):
    """Banks always write two decimals: "-12.50" and "-12,50" are both -1250."""
    return int(amount.replace(".", "").replace(",", ""))
