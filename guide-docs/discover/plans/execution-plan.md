# Execution Plan - Module 3a

## Files to Change

**1. `finnacle_mcp_server/server.py`**
- Add a Pydantic model `GetMyExpenseClaimsInput` with no fields (empty class body or just `pass`)
- Add the `get_my_expense_claims` tool function with the `@mcp.tool()` decorator
- Inside the tool:
  - Read `asker_id` from `ctx.request_context.meta` using `getattr()`
  - Raise an error if `asker_id` is None
  - Read and parse `data/expense_claims.csv`
  - Filter claims where `employee_id` equals `asker_id`
  - Sort by `expense_date` descending (newest first)
  - Log at info level who called it and claim count
  - Return the filtered, sorted claims as a JSON string

## Tests to Write

No new test files. The locked test file `tests/test_module3a.py` already has all required tests:
- Tool exists and is listed
- E017 sees only their claim
- E012 sees only their claims in correct order
- Each claim has all fields
- Tool accepts no inputs
- Call without asker raises error
- Unknown employee gets empty list

## Tests to Run

1. `uv run pytest tests/test_module3a.py` - All 7 tests must pass
2. `uv run tools_check.py --as E017` - Should list only EXP-0033
3. `uv run tools_check.py --as E012` - Should list only E012's claims
4. `uv run check.py` - All lines must pass

## What Will NOT Be Done

- No changes to `mcp_runtime.py`, `handler.py`, or any other files
- No changes to `tests/test_module3a.py` (it's locked)
- No new employee validation against `employees.csv` (not required; unknown employees get empty list)
- No caching of CSV data (the tool reads fresh each time, which is fine for a local help desk)
- No additional tools or features beyond `get_my_expense_claims`

## CSV Reading Approach

The tool will use Python's `csv.DictReader` to read `data/expense_claims.csv`. The path will be relative to the project root (where `server.py`'s parent folder is). Each row becomes a dictionary with the CSV headers as keys, making it easy to filter and return as JSON.
