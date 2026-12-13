# Requirements - Module 3a: get_my_expense_claims Tool

## Goal

Add a secure tool to the MCP server that lets employees retrieve their own expense claims. The tool prevents employees from seeing anyone else's claims by reading who is asking from the system, never from the AI model's arguments.

## Functional Requirements

**FR1: Tool declaration**  
The tool is named `get_my_expense_claims` and accepts zero inputs. A Pydantic model with no fields enforces this, so the AI model has no way to specify an employee ID.

**FR2: Identity from system**  
The tool reads `asker_id` from `ctx.request_context.meta` using `getattr(ctx.request_context.meta, "asker_id", None)`. If `asker_id` is None, the tool raises an error: "No asker_id provided in request metadata".

**FR3: Data retrieval**  
The tool reads `data/expense_claims.csv` and filters rows where `employee_id` matches the asker_id. If the asker_id doesn't match any employee or has no claims, the tool returns an empty JSON list `[]`.

**FR4: Sorting**  
Claims are sorted by `expense_date` (the date the expense occurred), newest first (descending order).

**FR5: Response format**  
The tool returns a JSON list of claim objects. Each object contains all fields from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates are in YYYY-MM-DD format, amounts are numbers in rupees.

**FR6: Tool description**  
The docstring tells the AI model what the tool returns, the format of each field, that amounts are in rupees, and that it takes no input.

**FR7: Logging**  
The tool logs at info level who called it and how many claims were returned, using `logger.info()` to standard error. No output goes to standard output, which the MCP protocol uses.

## Guardrails

**GR1: No cross-employee access**  
The tool filters claims by `asker_id` from the request metadata. The AI model cannot specify a different employee. This is enforced by:
- Zero-field Pydantic input model (the model has no parameter to write)
- Reading asker_id inside the tool from `ctx.request_context.meta`, not from arguments

**Test:** Call the tool as E017; verify it returns only EXP-0033 (E017's claim), never claims of E012 or other employees.

**GR2: Authentication required**  
If `asker_id` is missing from the request metadata, the tool raises an error immediately, before reading any data.

**Test:** Call the tool with no metadata; verify it raises an error mentioning "asker" and does not return claims.

**GR3: No information leakage**  
The tool returns an empty list for both "unknown employee" and "employee with no claims", so an attacker cannot test whether an employee ID exists.

**Test:** Call the tool as E999 (not in employees.csv); verify it returns `[]`, not an error.

## How Requirements Will Be Tested

1. **pytest tests/test_module3a.py** - All seven tests pass:
   - Tool exists and is listed by the MCP server
   - E017 sees only their claim (EXP-0033)
   - E012's claims come in correct order (newest expense_date first)
   - Each claim has all required fields
   - Tool schema shows zero input properties
   - Call with no asker_id raises an error
   - Unknown employee E999 gets an empty list

2. **tools_check.py** - Manual tool calls:
   - `--as E017` returns only EXP-0033
   - `--as E012` returns only E012's claims

3. **check.py** - Code quality checks pass for all modified lines.
