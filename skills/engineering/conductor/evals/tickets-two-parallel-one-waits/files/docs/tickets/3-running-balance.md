# 3: Running balance in the CSV

Needs ticket 1.

- `to_csv(entries, balance=True)` adds a last column `balance`: the sum up to and including that line, in the same format as `amount`.
- Without `balance=True` the output is exactly what ticket 1 gives.
