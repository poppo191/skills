# Caching totals by the invoice's "id" field gives stale totals
- **Tried:** a dict in invoice.py keyed by invoice["id"], since ids are unique and the lookup is cheap
- **What happened:** month-end came out 1,204,300 cents short; corrected invoices kept their first total
- **Cause:** importers correct lines in place, so the same id has different lines later
- **Do instead:** nothing yet for a shared cache; compute each total once inside the report that needs it
- **Applies when:** invoices are mutable. Worth trying again if they become immutable
- **Evidence:** 2026-10-02, reverted in the November close
