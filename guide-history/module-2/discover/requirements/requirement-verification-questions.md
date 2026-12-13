# Requirements Verification Questions - Module 2

## Question 1: Rule text boundaries
When parsing rules from the handbook, should the rule's text include:
- A) Only the paragraph(s) between the rule heading and the next heading (no blank lines)
- B) Everything from after the heading to just before the next heading starts (including blank lines)
- C) The content plus the heading itself in the text field
- D) Other (please describe)

**Recommended:** B - Everything between headings including blank lines, so the full context is preserved for embedding.

**Reason:** The embedding model needs the complete text to understand context. Blank lines don't hurt similarity search.

[Answer]:B

---

## Question 2: Handling the last rule in the handbook
The last rule (AUTO-001) has content after it (the "How to claim" section). Should:
- A) AUTO-001's text stop at "How to claim" (treat it as an implicit next heading)
- B) AUTO-001's text include everything to the end of file
- C) Parse "How to claim" as a separate rule even though it has no ID
- D) Other (please describe)

**Recommended:** A - Stop at "How to claim" since it's a new section (level-2 heading `##`), not part of AUTO-001.

**Reason:** The structure shows AUTO-001 ends where the new section begins. Including unrelated content would pollute the embedding.

[Answer]:A

---

## Question 3: Score calculation when distance is negative or > 1
Chroma sometimes returns distances slightly outside [0,1] due to floating point. Should the score:
- A) Be exactly `1 - distance` even if it goes negative or above 1
- B) Be clamped: `max(0, min(1, 1 - distance))`
- C) Raise an error if distance is outside [0,1]
- D) Other (please describe)

**Recommended:** B - Clamp to [0,1] to guarantee the documented range.

**Reason:** The tests and handler expect scores in [0,1]. Clamping handles floating-point edge cases gracefully.

[Answer]:B&C

---

## Question 4: Multiple mentions of the same rule ID in the reply
If the reply says "FIN-001 allows meals (see FIN-001 again)", should `found_rule_ids()` return:
- A) `["FIN-001"]` (deduplicated, only once)
- B) `["FIN-001", "FIN-001"]` (each mention)
- C) Other (please describe)

**Recommended:** A - Return each ID only once, in the order it first appears.

**Reason:** The citations list in the UI shows each source once. Duplicates would be confusing.

[Answer]:A

---

## Question 5: Case sensitivity for rule IDs in the reply
If the reply says "fin-001" (lowercase) or "Fin-001" (mixed case), should it match:
- A) Only exact case: "FIN-001"
- B) Case-insensitive matching
- C) Other (please describe)

**Recommended:** A - Exact case only, since the RULE_ID pattern is `[A-Z]+-\d{3}` (all caps).

**Reason:** Gemini should return properly formatted IDs. If it doesn't, that's a signal the ID might be wrong.

[Answer]: A

---

## Question 6: Order of rule IDs when scores are tied
If two passages have identical scores, should `search()` return them:
- A) In handbook order (the order they appear in the original document)
- B) Alphabetically by rule_id
- C) In whatever order Chroma returns them
- D) Other (please describe)

**Recommended:** C - Whatever order Chroma returns, since ties are rare and the order doesn't affect correctness.

**Reason:** Simpler implementation. Chroma's internal ordering is good enough for tied scores.

[Answer]: C

---

## Assumptions

1. The `RULE_ID_PATTERN` regex correctly matches all rule headings in the handbook (we trust the given pattern).
2. The handbook structure is consistent: every rule has the format `### **RULE-ID Title**`.
3. `embed_question()` and `open_collection()` are correct and we use them as black boxes.
4. The cleaned handbook text from `clean_markdown()` is what we parse (no need to re-clean).
5. All rules have unique IDs (no duplicates like two FIN-001 rules).
6. Chroma's cosine distance metric is already configured in the collection (we don't change it).
