# 1: CSV export opens wrong in the accountant's spreadsheet

- `to_csv` writes an `amount` column in place of `cents`, with two decimals: 500 is `5.00`, -5 is `-0.05`.
- A note with a comma, a quote or a line break comes back unchanged when the file is read with Python's `csv` module.
- Lines still end in `\n`.
