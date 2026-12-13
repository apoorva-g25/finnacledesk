# Requirements: Module 2 - RAG over the Handbook

## Goal
Enable FinnacleDesk to answer finance questions using the company handbook instead of Gemini's general knowledge. The desk searches the handbook for relevant rules, gives them to Gemini as context, and shows only rules the search actually found as sources. This prevents hallucinated rule IDs (like FIN-099) from appearing as citations.

## Functional Requirements

### FR1: Parse handbook into rules
`split_into_rules(text)` splits the cleaned handbook into 12 rules, one passage per rule.

**What it does:**
- Finds each rule heading that matches `RULE_ID_PATTERN`: `### **FIN-001 Meals**`
- Extracts rule_id ("FIN-001"), title ("Meals"), and text (everything from after the heading to the start of the next heading, including blank lines)
- Stops each rule's text at the next level-2 or level-3 heading (`##` or `###`), so AUTO-001 stops at "## How to claim"
- Returns a list of dicts with `rule_id`, `title`, `text`, and `full_content` (formatted as `"{rule_id} {title}\n\n{text}"` for embedding)

**Testing:** `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` checks FIN-001 has "2,500" in its text but not "FIN-003" (proving it stops at the next rule).

### FR2: Search handbook by semantic similarity
`search(question)` finds the TOP_K=5 handbook passages most similar to the question, using embeddings and cosine distance.

**What it does:**
- Calls `embed_question(question)` to get the question's vector
- Calls `open_collection()` to get the Chroma index
- Queries the collection for the TOP_K nearest neighbors
- Converts each passage's cosine distance to a score: `max(0, min(1, 1 - distance))`
- Logs a warning if distance is outside [0, 1] before clamping
- Returns a list of dicts (best match first), each with `rule_id`, `title`, `text`, `source`, and `score`

**Testing:** `test_the_closest_rule_comes_first()` checks FIN-003 ranks first when the fake embedder points at it, with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` checks scores are descending, in [0,1], and all fields are present.

### FR3: Filter rule IDs to prevent hallucinations
`found_rule_ids(reply, passages)` returns only the rule IDs that both (1) the reply mentions AND (2) the search actually found, in the order the reply first mentions them.

**What it does:**
- Scans the reply text for all strings matching `RULE_ID` pattern: `\b[A-Z]+-\d{3}\b` (exact case)
- Keeps only IDs that appear in `passages[i]["rule_id"]`
- Deduplicates: each ID appears once, in the order it first appears in the reply
- Returns a list of strings

**Testing:** `test_only_rule_ids_the_search_found_are_kept()` checks that "FIN-099" is filtered out when passages only contain FIN-001 and FIN-003. `test_a_made_up_rule_is_never_shown_as_a_source()` checks the full flow: handler shows only FIN-001 as a citation, not the hallucinated FIN-099.

## Guardrails

**G1: No hallucinated sources**
- **What must never happen:** A rule ID that the search didn't find (like FIN-099) appears in the citations shown to the user.
- **How code enforces it:** `found_rule_ids()` filters the reply's IDs against `passages`, so only IDs from the search results are returned. The handler uses this filtered list to build citations.
- **Testing:** `test_a_made_up_rule_is_never_shown_as_a_source()` and criterion 4 (`ask.py` with FIN-099 shows no citation).

**G2: Rules don't overlap**
- **What must never happen:** One rule's text includes the next rule's heading or content, breaking the index.
- **How code enforces it:** `split_into_rules()` stops each rule at the start of the next heading (level-2 `##` or level-3 `###`).
- **Testing:** `test_each_rule_has_its_id_title_and_text()` checks FIN-001's text doesn't contain "FIN-003".

**G3: Score range is guaranteed**
- **What must never happen:** A score outside [0, 1] breaks the confidence calculation or UI display.
- **How code enforces it:** `search()` clamps the score with `max(0, min(1, 1 - distance))` and logs a warning if clamping occurred.
- **Testing:** `test_passages_are_best_first_with_all_their_fields()` checks all scores are in [0, 1].

**G4: No changes to given code**
- **What must never happen:** Breaking the download, embedding, or handler logic by modifying given functions.
- **How code enforces it:** Only `split_into_rules()`, `search()`, and `found_rule_ids()` are implemented. All other functions remain unchanged.
- **Testing:** Code review in execution plan stage, plus running `uv run build_index.py` and `uv run ask.py` to verify end-to-end flow.

## Success Criteria
1. `uv run pytest tests/test_module2.py` - all tests pass (live test skipped)
2. `uv run build_index.py` - ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` - shows no citation for FIN-099
5. `uv run check.py` - every line passes
