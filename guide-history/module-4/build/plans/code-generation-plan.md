# Code Generation Plan: Module 4

## Implementation steps for decide_claim() in claim_rules.py

- [x] Parse the expense_date string to a datetime.date object using strptime with format "%Y-%m-%d"

- [x] Build a set of (normalized_vendor, date) pairs from earlier_claims:
  - [x] For each earlier claim, normalize the vendor to lowercase and collapse whitespace
  - [x] Parse the earlier claim's expense_date to a date object
  - [x] Add the tuple (normalized_vendor, date) to the set

- [x] Check FIN-001 (meal limit):
  - [x] Get the grade from the claim
  - [x] Check if the grade exists in rules["meal_limit"]
  - [x] If yes, check if claim["amount"] <= rules["meal_limit"][grade]
  - [x] Create the check dict with rule_id="FIN-001", name, checked string, and passed boolean

- [x] Check FIN-003 (deadline):
  - [x] Calculate age in days as (today - expense_date).days
  - [x] Check if age <= rules["max_age_days"]
  - [x] Create the check dict with rule_id="FIN-003", name, checked string, and passed boolean

- [x] Check FIN-008 (duplicate):
  - [x] Normalize the claim's vendor to lowercase and collapse whitespace
  - [x] Check if (normalized_vendor, expense_date) is in the earlier_claims set
  - [x] Create the check dict with rule_id="FIN-008", name, checked string, and passed boolean

- [x] Determine decision and decided_by:
  - [x] If FIN-008 failed (duplicate): decision="refused", decided_by="FIN-008"
  - [x] Else if FIN-003 failed (past deadline): decision="refused", decided_by="FIN-003"
  - [x] Else if all three checks passed: decision="approved", decided_by="AUTO-001"
  - [x] Else (FIN-001 failed or other issue): decision="manager_review", decided_by=""

- [x] Return the result dict with decision, decided_by, and checks array (3 checks in order: FIN-001, FIN-003, FIN-008)

## Helper function (optional)

- [x] Consider writing a normalize_vendor() helper function to avoid duplicating the normalization logic

## After implementation

- [x] Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass

- [x] Run `uv run pytest` and verify all earlier module tests still pass

- [x] Run the end-to-end test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`

- [x] Run `uv run check.py` and verify all checks pass
