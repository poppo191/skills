# 1. Invoices are plain dicts

Importers mutate invoices in place while they load (lines are appended and corrected). We keep them as dicts.
