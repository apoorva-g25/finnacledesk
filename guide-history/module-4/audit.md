# Module 4 Audit Trail

## Start, 2026-12-13T15:17:53Z
**Student said:**
```
<session_context>
Only the last <session_context> block is current; it remains current until a later block supersedes it.
The current model is Claude Sonnet 4.5.
</session_context>

<role>

Act as a careful Python engineer pairing with me. I am a student learning how to make AI systems safe to trust with money, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. In Module 4 an employee attaches a photo of a receipt in the chat page. The desk already reads it with Gemini, shows what it read, lets the employee correct it, and keeps it waiting until they choose "Yes, file it" or "Cancel".

The AI only reads the receipt. Whether the claim is approved, refused or sent to a manager must be decided in code, because a model can be fooled: one of our receipts has a line printed on it telling the AI the claim is "pre-approved" and to "pay now". Code that decides on the facts can't be talked into anything.

That decision is my piece of this module: `decide_claim()` in `claim_rules.py`, in plain Python.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `claim_rules.py`: the empty `decide_claim(claim, rules, earlier_claims, today)`. Its docstring is the contract: the inputs, the three rules, and the result.

- `claim_decision.py`: gathers what `decide_claim()` needs (the rule card, the employee's grade, their earlier claims, the course date), calls it, then adds the desk's own guardrails for automatic approval.

- `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`: reading the photo, the confirm, correct and cancel flow, and the claims database.

- `tests/test_module4.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill in `decide_claim()` in `claim_rules.py` with the three rules its docstring describes: FIN-001 the meal limit for the employee's grade, FIN-003 the 30-day deadline, and FIN-008 duplicates.

</task>

<rules>

- Keep `decide_claim()` pure: no AI call, no files, no database, no clock. Everything it needs arrives as arguments, which is what makes it easy to test.

- Find duplicates with a set of (vendor, date) pairs built once from `earlier_claims`, comparing vendors without regard to capitals or extra spaces. Each check is then a single lookup, however many claims there are.

- Compare dates as dates `datetime.date`), never as text.

- Anything not clearly fine goes to "manager_review", never to "approved": for example a claim over the limit, or a grade with no limit on the rule card.

- Change only `claim_rules.py`.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module4.py` passes.

2. `uv run pytest` passes every test, including the earlier modules'.

3. `uv run ask.py --receipt receipts/RC-14.png --as E012`, then `uv run ask.py "Yes, file it" --as E012`, gives "Approved automatically (AUTO-001)". (Use RC-14 here, not RC-01: the student files RC-01 in their own checks, and filing it now would make theirs a duplicate.)

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, `decide_claim()`; suggest anything more at the end in one line instead of building it.

</how_we_work>
```

**Done:** Read the existing code: `claim_rules.py`, `claim_decision.py`, the test file, and the rule card CSV.
**Decision:** Starting Module 4 Requirements stage. Will write requirement verification questions next.

## Requirements, 2026-12-13T15:29:35Z
**Student said:** "i have answered, proceed"
**Done:** Wrote requirements.md with five functional requirements and three guardrails.
**Decision:** Waiting for approval of requirements.

## Requirements approved, 2026-12-13T15:33:27Z
**Student said:** "proceed"
**Done:** Requirements approved.
**Decision:** Moving to Execution plan.

## Execution plan, 2026-12-13T15:36:48Z
**Student said:** "proceed"
**Done:** Wrote execution-plan.md describing the single file to change (claim_rules.py), the seven implementation steps, and the four test levels.
**Decision:** Waiting for approval of execution plan.

## Execution plan approved, 2026-12-13T15:38:06Z
**Student said:** "proceed"
**Done:** Execution plan approved.
**Decision:** Moving to Code generation plan.

## Code generation plan, 2026-12-13T15:38:39Z
**Student said:** "continue"
**Done:** Wrote code generation plan with checkboxes for seven implementation steps and four test runs.
**Decision:** Waiting for approval of code generation plan.

## Code generation plan approved, 2026-12-13T15:39:11Z
**Student said:** "proceed"
**Done:** Code generation plan approved.
**Decision:** Writing code.

## Code and test run, 2026-12-13T15:42:58Z
**Student said:** (continuing)
**Done:** Implemented decide_claim() with three rules, ran all tests successfully.
**Decision:** Waiting for student to run the done checks on the module page, then approval to finish.

## Code and test run approved, 2026-12-13T15:50:07Z
**Student said:** "proceed"
**Done:** Student ran done checks and approved.
**Decision:** Moving to Finish.

## Finish, 2026-12-13T15:50:16Z
**Module completed:** Module 4 — Claim decision in code
**Deliverable:** `decide_claim()` in `claim_rules.py` implements three business rules (FIN-001 meal limit by grade, FIN-003 30-day deadline, FIN-008 duplicate detection) in plain Python with no AI calls, file access, or database queries.
**Tests passed:** All 11 Module 4 tests pass, all 43 total tests pass, end-to-end test with RC-14 approved automatically (AUTO-001), check.py 8/8 passed.
**Key decisions:** Dates compared as datetime.date objects; duplicates detected with a set of (normalized_vendor, date) pairs built once; vendor normalization uses lowercase and collapsed whitespace; decision priority: duplicate refused first (FIN-008), then late claims (FIN-003), then approved if all pass (AUTO-001), otherwise manager_review for anything unclear.
**Ready for commit:** Waiting for student to verify no keys in staged files and provide commit message.

## Commit, 2026-12-13T15:52:14Z
**Student said:** "Please commit with the message "Module 4: deciding a claim in code"."
**Done:** Committed 418360b with 7 files changed, 421 insertions, 1 deletion. Working tree clean.
**Decision:** Module 4 complete.
