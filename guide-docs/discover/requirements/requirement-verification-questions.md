# Requirement Verification Questions: Module 4

## Question 1: What happens when a claim is exactly 30 days old?
The docstring says "at most max_age_days old passes (30 days passes, 31 fails)" and the test confirms that a claim 30 days old passes. I want to verify: is the age measured from the expense_date to today, inclusive of both days?

**Options:**
- A. Age = (today - expense_date).days, so 30 days means exactly 30 days difference (expense on Nov 9, today Dec 9)
- B. Age = number of days elapsed, counting both the expense date and today
- C. Other (please describe)

**Recommended:** A — This is how Python's date subtraction works, and the test shows expense_date="2026-11-09" passes when today is 2026-12-09, which is 30 days difference.

[Answer]:A

## Question 2: When comparing vendors for duplicates, how should we handle different spellings?
The rule says "ignoring capitals and extra spaces". I want to confirm we only normalize capitals and spaces, not punctuation or spelling variations.

**Options:**
- A. Normalize to lowercase and collapse all runs of whitespace to a single space (so "Cafe  Aroma" becomes "cafe aroma", matching "CAFE AROMA")
- B. Also remove punctuation (so "Cafe-Aroma" matches "Cafe Aroma")
- C. Use fuzzy matching to catch slight spelling differences
- D. Other (please describe)

**Recommended:** A — The docstring specifically says "ignoring capitals and extra spaces" and the test shows "Cafe  Aroma " (with extra spaces) matching "CAFE AROMA", with no mention of punctuation handling.

[Answer]:A

## Question 3: If a claim fails multiple rules, which decided_by takes priority?
The docstring says duplicates are refused with decided_by "FIN-008", else deadline failures with "FIN-003". The test confirms a duplicate that is also past the deadline returns FIN-008.

**Options:**
- A. Check in order (FIN-001, FIN-003, FIN-008) and stop at the first failure
- B. Check all three rules, but when multiple fail, use priority: FIN-008 first, then FIN-003, then blank for FIN-001 failure
- C. Other (please describe)

**Recommended:** B — The docstring says "refused if a duplicate... else refused if past the deadline", showing that FIN-008 takes priority even if FIN-003 also fails. The test `test_a_duplicate_wins_over_the_deadline` confirms this. We still check all three rules to populate the checks array.

[Answer]:B

## Question 4: What should the "checked" field contain for each rule?
Each check needs {"rule_id", "name", "checked": "<what was compared>", "passed"}.

**Options:**
- A. A human-readable string showing the actual values compared (e.g., "₹2501 against limit of ₹2500 for grade 3")
- B. A simple statement of what was checked (e.g., "meal limit for grade 3")
- C. The actual values in a structured format
- D. Other (please describe)

**Recommended:** A — The test checks that each "checked" field is truthy (not empty) and is a string. Human-readable comparison values help the student see exactly what was tested.

[Answer]:A

## Assumptions

1. **Date strings are in YYYY-MM-DD format:** The expense_date arrives as a string (from the claim dict) and needs to be parsed to compare with today (a date object).

2. **The checks array should always contain three checks:** One for each of FIN-001, FIN-003, and FIN-008, in that order, regardless of which rules pass or fail.

3. **Earlier claims vendor and expense_date are already strings:** From the claims database, these arrive as strings that need normalization (vendor) and parsing (date).

4. **Empty or missing grade means no limit is known:** A grade of "" or one not in the meal_limit dict should result in manager_review, as confirmed by test_no_known_limit_for_the_grade.

5. **The function is deterministic:** Given the same inputs, it always returns the same result, with no randomness or external state.
