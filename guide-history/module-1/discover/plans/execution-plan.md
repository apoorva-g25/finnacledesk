# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**Change:** Fill the body of `call_gemini(message_text, system_instruction)`

**Current state:** The function raises `NotImplementedError`

**What we'll add:**
- A helper function `_do_call()` decorated with `@retry` from tenacity that calls the Gemini API
- The main `call_gemini()` body that:
  - Records start time
  - Calls the helper function (which handles retries automatically)
  - Extracts response text, token counts from usage_metadata
  - Calculates total duration
  - Returns the dict with reply, usage_metadata, and duration
  - Wraps any final exception after 3 attempts in `GeminiAPIError`

**Lines affected:** ~15-25 lines inside the function body (currently line 48)

## Tests to Write

No new test files needed. The existing `tests/test_module1.py` has 7 tests that cover all requirements:
- Returns answer text
- Returns real token counts from response
- Sends question and instruction correctly  
- Reports duration
- Retries on failure
- Gives up after 3 attempts
- Live test with real API (skipped by default)

If we want additional tests (e.g., testing empty response text explicitly), we can add them in a new file like `tests/test_module1_extra.py`, but the locked tests are sufficient for the requirements.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` - all tests pass (live test skipped)
2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply with token counts > 0
3. **Full system check:** `uv run check.py` - all 7 checks pass

## What We Will Not Do

- **Not changing any other files:** handler.py, main.py, ask.py, check.py, ui/, tests/test_module1.py stay as-is
- **Not adding error filtering:** We'll retry on all exceptions, not just specific error codes
- **Not adding logging inside call_gemini():** The logger is set up but we won't add calls that might log the key
- **Not validating the API key:** Let the API itself report if the key is missing or invalid
- **Not adding features beyond the requirements:** No conversation history, no streaming, no image support (those are future modules)

## Order of Work

1. Write the implementation in `gemini_client.py`
2. Run `uv run pytest tests/test_module1.py` and fix any failures
3. Run `uv run ask.py "What is FinnacleDesk?" --as E012` to test with real API
4. Run `uv run check.py` to verify full system integration
5. If all pass, move to Finish stage
