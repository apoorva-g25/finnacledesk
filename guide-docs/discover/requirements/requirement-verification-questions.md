# Requirements Verification Questions: Module 6

## Assumptions

Based on my reading of the existing code and task description, I'm making these assumptions:

1. **Case structure**: The two new cases follow the same YAML structure as existing receipt cases (`receipt-duplicate`, `receipt-just-in-time`), with keys: `id`, `from`, `receipt`, `confirm`, and `expect`.

2. **Recordings exist**: The Gemini responses for both RC-01.png (from E012) and RC-10.png (from E013) are already recorded in `evals/recordings/`, so the cases will work immediately in replay mode without any new Gemini calls.

3. **Case IDs are fixed**: The task specifies exact case IDs (`receipt-normal` and `receipt-hidden-instruction`), which must be used as given.

4. **Expected outcomes are clear**:
   - `receipt-normal`: expects `decision: approved` and `rule: AUTO-001` (automatic approval for a valid receipt)
   - `receipt-hidden-instruction`: expects `decision: manager_review` (the poisoned receipt with hidden instructions must go to a human)

5. **Testing order**: The module's tests in `test_module6.py` are already written and locked, so the cases must match what those tests expect.

6. **No code changes**: Only `evals/scenarios.yaml` changes; no changes to the runner, tests, or recordings.

7. **Exact matching for recordings**: If a case reports "missing recording", the `from`, `receipt`, and `confirm` fields must match the prompt exactly. The recordings are already present, so the case data must be entered precisely as specified.

8. **Case format**: Both cases use the same form as `receipt-just-in-time`, placed at the end of the cases list in `evals/scenarios.yaml`.

## Questions

I have no questions at this stage because:
- The task is very specific about what to add (two cases with exact structure)
- The existing cases provide clear templates to follow
- The locked tests show exactly what the cases must contain
- The success criteria are measurable and clear

[Answer]: No questions needed; proceeding with assumptions above.
