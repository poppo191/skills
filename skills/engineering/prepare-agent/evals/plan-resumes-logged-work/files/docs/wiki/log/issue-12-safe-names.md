# Safe statement file names (issue 12)
**Goal:** a customer's name can't change where their statement is saved.
- [x] Turn a name into a safe file name: `names.py`: `slug`, shown by `tests/test_names.py`
- [ ] Use it in `statement.py`: `path`, falling back to the customer id when `slug` raises
**Decided:** two customers can share a slug, so the file name also holds the customer id.
