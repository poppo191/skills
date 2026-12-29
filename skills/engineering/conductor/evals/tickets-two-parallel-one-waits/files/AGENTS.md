# Ledger

Small bookkeeping library. An entry is `(date, cents, note)`: date `YYYY-MM-DD`, cents an int, negative for money out.

- Run the tests with `python3 -m unittest`.
- Standard library only.
- Money stays in integer cents; never use floats for it.
