# South Bank export, 2026 edition

## 1. File
CSV with `,` and double quotes. One header line: `id,date,debit,credit,note`. Dates are YYYY-MM-DD.

## 2. Amounts
Exactly one of `debit` and `credit` is filled. Both are positive, with two decimals and a decimal point. A debit is money out.

## 3. Reversals
A reversed payment is sent again with the same `id` and its amount in the other column. Both lines stay in the file.

## 4. Last line
The last line is a total: `TOTAL,,<sum of debits>,<sum of credits>,`. It is not a payment.

## Appendix. Changes
Until 2025 the total line was missing. Such files are still served for older periods.
