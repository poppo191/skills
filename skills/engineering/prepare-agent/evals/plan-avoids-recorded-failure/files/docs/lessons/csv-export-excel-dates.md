# Excel rewrites ISO dates in the CSV export
- **Tried:** writing dates as 2026-10-02
- **What happened:** Excel showed them in the reader's locale
- **Cause:** Excel guesses types on open
- **Do instead:** export xlsx
- **Applies when:** a person opens the file in Excel
- **Evidence:** 2026-09-14
