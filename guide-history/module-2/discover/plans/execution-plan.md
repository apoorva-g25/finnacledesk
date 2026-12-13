# Execution Plan: Module 2 - RAG over the Handbook

## Files to Change

### 1. `build_index.py` - implement `split_into_rules()`
**What changes:** Fill in the function that parses the handbook into rules.

**How it works:**
- Use `RULE_ID_PATTERN.finditer()` to find all matches: each match gives the rule ID, title, and position of the heading
- For each match, extract the text from the end of the heading to the start of the next heading (or end of file)
- Stop at the next level-2 (`##`) or level-3 (`###`) heading, so AUTO-001 stops at "## How to claim"
- Build the dict with rule_id, title, text (stripped), and full_content
- Return the list

**Why here:** The building and embedding logic already calls this function, so we just fill the gap.

### 2. `handbook_search.py` - implement `search()`
**What changes:** Fill in the function that finds the TOP_K closest passages.

**How it works:**
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the Chroma collection
- Query with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Chroma returns `ids`, `distances`, and `metadatas` lists
- For each result, calculate score as `max(0, min(1, 1 - distance))`
- Log a warning if distance is outside [0, 1] before clamping
- Build a dict for each passage with rule_id, title, text, source (from metadata), and score
- Return the list (Chroma already sorts by distance, so best is first)

**Why here:** This is the retrieval step of RAG. It bridges the question and the handbook index.

### 3. `handbook_search.py` - implement `found_rule_ids()`
**What changes:** Fill in the function that filters rule IDs.

**How it works:**
- Use `RULE_ID.findall(reply)` to extract all IDs from the reply text
- Build a set of IDs from `passages` for fast lookup: `{p["rule_id"] for p in passages}`
- Keep only IDs that appear in both the reply and the passages set
- Deduplicate while preserving order: iterate through reply IDs, skip if already seen
- Return the filtered list

**Why here:** This prevents hallucinations. It's a pure filter function with no AI call or database access.

## Tests to Write

No new tests needed. The locked test file `tests/test_module2.py` covers:
- Splitting: 12 rules, correct IDs, correct text boundaries
- Searching: best match first, scores in [0,1], all fields present
- Filtering: only found IDs are kept, made-up IDs are dropped

If I want to add extra tests (e.g., edge cases like empty reply, or no passages), I'll create `tests/test_module2_extra.py`.

## What We Will NOT Do

- Change the download, cleaning, or embedding logic in `build_index.py`
- Change `open_collection()` or `embed_question()` in `handbook_search.py`
- Modify `handler.py`, `main.py`, or the UI
- Change `tests/test_module2.py` (it's locked)
- Add new dependencies or change `chromadb` version (pinned at 1.5.9)
- Build any features beyond the three required functions

## Verification Steps

After implementing:
1. Run `uv run pytest tests/test_module2.py` - all tests pass
2. Run `uv run build_index.py` - ends with "Rules indexed: 12"
3. Run `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
4. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - no citation for FIN-099
5. Run `uv run check.py` - every line passes
