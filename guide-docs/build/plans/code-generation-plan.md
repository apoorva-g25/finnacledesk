# Code Generation Plan: Module 2 - RAG over the Handbook

## Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] For each match, extract rule_id (group 1) and title (group 2)
- [x] Calculate text start position (end of the current match)
- [x] Find text end position (start of next level-2 or level-3 heading, or end of file)
- [x] Extract and strip the text between start and end
- [x] Build full_content as `f"{rule_id} {title}\n\n{text}"`
- [x] Return list of dicts with rule_id, title, text, and full_content

**Why this order:** This is the foundation. Without rules parsed, we can't build the index or test searching.

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embed_question(question)` to get the query embedding
- [x] Call `open_collection()` to get the Chroma collection
- [x] Query with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract ids, distances, and metadatas from the query result
- [x] Loop through results (use `zip()` to align the three lists)
- [x] For each result, calculate score: `max(0, min(1, 1 - distance))`
- [x] Build passage dict with rule_id, title, text, source (from metadata), and score
- [x] Return the list of passages

**Why this order:** With rules parsed and indexed, we can now search. This enables the retrieval step of RAG.

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Extract all rule IDs from reply using `RULE_ID.findall(reply)`
- [x] Build a set of passage IDs: `{p["rule_id"] for p in passages}`
- [x] Filter reply IDs: keep only those in the passage set
- [x] Deduplicate while preserving order using a seen set
- [x] Return the filtered, deduplicated list

**Why this order:** This is the final filter. It uses the search results to prevent hallucinations.

### Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py -v` and confirm all tests pass
- [x] Run `uv run build_index.py` and confirm "Rules indexed: 12" appears
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and confirm FIN-001 is cited
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and confirm no citation for FIN-099
- [x] Run `uv run check.py` and confirm all lines pass

**Why this order:** Verification comes after all code is written, following the requirements' success criteria.
