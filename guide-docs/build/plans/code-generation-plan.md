# Code Generation Plan - Module 3a

## Steps

- [x] Import `csv` and `Path` from `pathlib` at the top of `server.py`

- [x] Define `GetMyExpenseClaimsInput` Pydantic model (empty class with no fields)

- [x] Define `get_my_expense_claims` tool function with:
  - `@mcp.tool()` decorator
  - `ctx: Context` parameter
  - Detailed docstring for the AI model

- [x] Inside the tool function:
  - [x] Read `asker_id` using `getattr(ctx.request_context.meta, "asker_id", None)`
  - [x] If `asker_id` is None, raise ValueError with message about missing asker_id
  - [x] Log at info level: "get_my_expense_claims called by {asker_id}"
  - [x] Construct path to `data/expense_claims.csv` using `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
  - [x] Open and read CSV with `csv.DictReader`, collecting all rows into a list
  - [x] Filter the list to keep only rows where `row["employee_id"] == asker_id`
  - [x] Sort filtered claims by `expense_date` in descending order (newest first)
  - [x] Log at info level: "Returned {count} claims for {asker_id}"
  - [x] Return `json.dumps(claims)` to serialize the list as JSON

- [x] Run all tests and verify success
