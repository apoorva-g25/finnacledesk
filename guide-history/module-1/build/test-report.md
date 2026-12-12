# Test Report - Module 1

## Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module1.py`

**Result:**
```
......s                                                                  [100%]
6 passed, 1 skipped in 4.99s
```

**Analysis:** All 6 unit tests pass. The 7th test (live test) is skipped as expected since RUN_LIVE is not set. Tests verify:
- Returns answer text ✓
- Returns real token counts ✓
- Sends question and instruction correctly ✓
- Reports duration ✓
- Retries on failure ✓
- Gives up after 3 attempts ✓

## CLI Test (ask.py)

**Command:** `uv run python ask.py "Hi" --as E012`

**Result:**
```json
{
  "reply": "Hello! I'm FinnacleDesk, the FinWorks employee service desk assistant. How can I help you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 1.43,
      "tokens": 63
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 39,
    "output_tokens": 24,
    "total_tokens": 63,
    "seconds": 1.43
  }
}
```

**Analysis:** ✓ Gemini returns a reply, and usage shows real token counts (39 input, 24 output, 63 total) all greater than zero. Duration of 1.43 seconds is reasonable.

## Full System Check (check.py)

**Command:** `uv run python check.py`

**Result:**
```
============================================================
FinnacleDesk Module 1 - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
============================================================
Results: 7/7 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Analysis:** All 7 checks pass:
1. Environment variables set ✓
2. Chat page loads ✓
3. Employees endpoint works ✓
4. Chat endpoint returns reply, steps, usage ✓
5. Gemini API responds ✓
6. LangSmith tracing configured ✓
7. Handler function works ✓

## Chat Route Test (POST /api/chat)

**Direct TestClient call:**
```
Status: 200
Reply present: True
Steps present: True
Usage present: True
Token counts: input=39, output=22, total=61
```

**Analysis:** ✓ The chat route works through the FastAPI endpoint, returning a valid response with real token counts.

## Retry Behavior Test

During testing, we encountered rate limiting (429 Too Many Requests). The retry logic worked correctly:
- Made 3 attempts total (logs show 3 POST requests)
- Used exponential backoff (~1s, ~2s, ~4s waits between attempts)
- After 3 failures, raised GeminiAPIError
- handler.py converted it to friendly message: "I apologize, but I'm having trouble connecting right now."
- Response correctly omitted usage field on error (as designed in handler.py)

This confirms the retry mechanism functions as specified in the requirements.

## Summary

**All success criteria met:**
1. ✓ `uv run pytest tests/test_module1.py` passes (6 passed, 1 skipped)
2. ✓ `uv run ask.py "Hi" --as E012` prints reply with real token counts > 0
3. ✓ `uv run check.py` all 7 checks pass
4. ✓ POST /api/chat route tested and working

The implementation correctly:
- Calls Gemini API with the specified client and parameters
- Returns real token counts from usage_metadata
- Retries up to 3 times with exponential backoff
- Raises GeminiAPIError after failures
- Measures total duration including retries
- Preserves @traceable decorator for LangSmith
- Keeps API key secure (never logged or printed)
