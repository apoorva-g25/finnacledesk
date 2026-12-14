# Requirements: Module 4 — Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse, or escalate an expense claim using three business rules, in plain Python with no AI calls, file access, or database queries. This ensures the decision logic cannot be manipulated by text on a receipt.

## Functional Requirements

### FR1: Check meal limit by employee grade (FIN-001)
The function must check the claim amount against the meal limit for the employee's grade from the rules dict. A claim at or under the limit passes; a claim over the limit fails. If the grade is empty or not in the meal_limit dict, the check fails (no known limit).

**Test:** `test_exactly_at_the_meal_limit_passes` verifies ₹2500 for grade 3 passes. `test_one_rupee_over_the_meal_limit_goes_to_the_manager_not_approval` verifies ₹2501 for grade 3 fails and results in manager_review. `test_the_limit_depends_on_the_grade` verifies different limits for different grades.

### FR2: Check claim age against deadline (FIN-003)
The function must check that the expense_date is at most max_age_days old, measured as `(today - expense_date).days <= max_age_days`. Claims exactly 30 days old pass; claims 31 days or older fail and are refused.

**Test:** `test_thirty_days_old_passes` verifies a claim from 30 days ago passes. `test_thirty_one_days_old_is_refused_by_fin_003` verifies a claim from 31 days ago is refused with decided_by "FIN-003".

### FR3: Check for duplicates (FIN-008)
The function must refuse a claim if any earlier claim from the same employee has the same vendor and expense_date. Vendor comparison normalizes to lowercase and collapses whitespace: "Cafe  Aroma " becomes "cafe aroma" to match "CAFE AROMA". The function builds a set of (normalized_vendor, date) pairs once from earlier_claims for fast lookup.

**Test:** `test_a_duplicate_is_refused_by_fin_008` verifies "Cafe  Aroma " on 2026-12-07 matches earlier "CAFE AROMA" on 2026-12-07. `test_same_vendor_on_another_day_is_not_a_duplicate` verifies same vendor on different dates is not a duplicate.

### FR4: Return the correct decision and decided_by
- If the claim is a duplicate, return `{"decision": "refused", "decided_by": "FIN-008"}`.
- Else if the claim is past the deadline, return `{"decision": "refused", "decided_by": "FIN-003"}`.
- Else if all three rules pass, return `{"decision": "approved", "decided_by": "AUTO-001"}`.
- Otherwise (over the meal limit or no known limit), return `{"decision": "manager_review", "decided_by": ""}`.

**Test:** `test_a_duplicate_wins_over_the_deadline` verifies FIN-008 takes priority when both duplicate and deadline fail.

### FR5: Record all three checks
The function must return a "checks" array with three entries, one for each rule in order: FIN-001, FIN-003, FIN-008. Each check contains rule_id, name, a human-readable "checked" string showing what was compared, and a boolean "passed" field.

**Test:** `test_each_check_says_what_was_compared` verifies each check has a non-empty "checked" string and a boolean "passed".

## Guardrails

**G1: No external dependencies inside decide_claim():** The function must not call AI models, read files, query databases, or access the system clock. All data arrives as arguments. This prevents prompt injection attacks through receipt text and makes the function easy to test.

**Code enforcement:** The function signature accepts only four arguments: claim dict, rules dict, earlier_claims list, and today date. The implementation uses only these arguments and the datetime.date class for date parsing.

**G2: Anything unclear goes to manager review, never to approval:** If a grade has no meal limit in the rules dict, or if the grade is empty, the claim goes to manager_review with decided_by "". This ensures the system never approves a claim it cannot verify.

**Code enforcement:** The FIN-001 check tests `claim["grade"] in rules["meal_limit"]` before checking the amount. If this test fails, the check's "passed" field is False, triggering manager_review in FR4.

**G3: Dates are compared as date objects, not strings:** The expense_date string is parsed to datetime.date before comparison with today. This prevents errors from text comparison (e.g., "2026-02-01" sorting after "2026-12-01").

**Code enforcement:** The implementation uses `datetime.datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()` to parse the date string.
