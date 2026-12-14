# Execution Plan: Module 4

## Files to change

### `claim_rules.py`
Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of three rules:

1. Parse the expense_date string to a date object
2. Build a set of (normalized_vendor, date) pairs from earlier_claims for duplicate checking
3. Check FIN-001: meal limit by grade
4. Check FIN-003: claim age against max_age_days deadline
5. Check FIN-008: duplicate vendor and date
6. Determine the decision and decided_by based on which rules passed
7. Return the result dict with decision, decided_by, and checks array

## Tests to run

1. **Module 4 tests:** `uv run pytest tests/test_module4.py` — 11 tests covering the three rules, edge cases (exactly at limit, exactly 30 days old), priorities (duplicate wins over deadline), and the checks array.

2. **All tests:** `uv run pytest` — Verify earlier modules still pass.

3. **End-to-end test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` — Should approve automatically with AUTO-001.

4. **Code quality:** `uv run check.py` — Style and type checking.

## What we will not do

- We will not change the test file `tests/test_module4.py` (it is locked).
- We will not change the given files: `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, or `handler.py`.
- We will not add extra features beyond the three rules (FIN-001, FIN-003, FIN-008).
- We will not add AI calls, file access, or database queries inside `decide_claim()`.
