# Execution Plan: Module 5

## Files to Change

### 1. `links.py` (modify)
Add imports for `hmac` and `hashlib` at the top, then implement the four functions:
- `sign()`: compute HMAC-SHA256 and return as hex
- `make_token()`: build the four-part token string
- `check_token()`: validate format, signature, and expiry
- `record_decision()`: execute the guarded UPDATE and return the row count result

This is the only application file that changes.

## Tests to Run

### Module 5 tests
- `uv run pytest tests/test_module5.py` — the locked tests for the four functions

### Integration tests
- `uv run pytest` — all tests from earlier modules must still pass
- `uv run approvals.py list` — must show waiting claims with their links
- `uv run approvals.py decide "<link>"` — must record the decision and refuse the second click
- `uv run check.py` — all project checks must pass

## What We Will Not Do

- Change any of the given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add new application files (the four functions fit in the existing `links.py`)
- Create a new test file (the locked tests are complete; if we wanted extra tests, we'd add them in a separate file, but that's not required)
- Touch the secret key file (`data/approval.key` is created automatically by `approvals.py` and stays in `.gitignore`)
- Modify database schema (we use the existing `claims` table with its `status` and `decided_by` columns)

## Order of Work

1. Add the two imports (`hmac`, `hashlib`) to `links.py`
2. Implement `sign()` — the foundation for the other functions
3. Implement `make_token()` — uses `sign()`
4. Implement `check_token()` — the most complex, validates format, signature, and expiry
5. Implement `record_decision()` — the database UPDATE with its WHERE guard
6. Run all tests and verify success criteria
