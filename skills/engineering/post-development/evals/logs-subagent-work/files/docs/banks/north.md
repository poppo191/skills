# North Bank export, version 4

## 1. File
Plain text in UTF-8, one payment per line, `;` between fields. No quoting: a `;` in a note is sent as `,`.

## 2. Header
Two header lines. The first is `NORTH;4`, the second names the columns.

## 3. Columns
`booked;value;amount;note`. Both dates are DD/MM/YYYY.
- `booked`: the day the payment shows on the account. Never changes.
- `value`: the day interest starts. The bank may correct it for up to 5 days, so the same payment can come with another value date in a later export.

## 4. Amount
Decimal comma, `.` between thousands, minus sign at the end: `1.250,00-` is -1250.00.

## Appendix A. Limits
At most 5,000 payments per file. Longer periods are cut off without a warning.

## Appendix B. Encoding
Exports are Latin-1.
