# 2: Totals per month

- `ledger.by_month(entries)` returns `{"YYYY-MM": cents}`, months in date order whatever order the entries come in.
- A month without entries is left out. No entries gives `{}`.
