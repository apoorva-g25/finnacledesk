# Requirements - Module 1: The Gemini Call

## Goal

Implement the `call_gemini()` function that sends a message to Google's Gemini AI model, retries on failures, and returns the response with accurate token counts and timing data. This enables FinnacleDesk to answer employee questions reliably while tracking the cost of each AI interaction.

## Functional Requirements

### FR1: Call Gemini API
Call Gemini using the Google GenAI client with the specified model, message text, and system instruction.

**Implementation:**
- Create a client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- Call `client.models.generate_content()` with:
  - `model=MODEL_NAME` (the constant already defined in the file)
  - `contents=message_text` (the user's question)
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**Test:** `test_it_sends_the_question_and_the_instruction()` verifies the model name, message text, and system instruction are passed correctly.

### FR2: Return Response Text
Extract the text from Gemini's response and return it in the `reply` field. If the response has no text, return an empty string `""`.

**Implementation:**
- Read `response.text` from the generate_content result
- Return `""` if no text is present (handles edge case gracefully)

**Test:** `test_it_returns_the_answer()` checks that the reply field contains the response text.

### FR3: Return Real Token Counts
Read the token counts from the response's usage metadata and return them with the exact key names the system expects. Never estimate or calculate these values.

**Implementation:**
- Read from `response.usage_metadata`:
  - `prompt_token_count` → return as `input_tokens`
  - `candidates_token_count` → return as `output_tokens`
  - `total_token_count` → return as `total_tokens`
- These counts determine the cost LangSmith reports, so they must be accurate

**Test:** `test_it_returns_the_real_token_counts()` verifies the usage_metadata dict has the correct keys and values from the response.

### FR4: Retry on Failures
If the API call fails, retry up to 3 times total with exponential backoff. After 3 failures, raise `GeminiAPIError`.

**Implementation:**
- Use tenacity's `@retry` decorator with:
  - `stop_after_attempt(3)` - maximum 3 attempts
  - `wait_exponential(multiplier=1, min=1, max=4)` - wait ~1s, ~2s, ~4s between attempts
- Retry on all exceptions (network errors, timeouts, rate limits, etc.)
- After 3 failed attempts, raise `GeminiAPIError` with message "Gemini unavailable after 3 attempts"

**Test:** 
- `test_a_failure_is_retried()` confirms a single failure triggers a second attempt
- `test_it_gives_up_after_three_attempts()` confirms exactly 3 attempts occur before raising GeminiAPIError

### FR5: Measure Duration
Track how long the call takes from start to finish, including all retry attempts and wait time.

**Implementation:**
- Capture time before first attempt and after final result
- Use `time.time()` for simple float-based duration in seconds
- Include retry waits in the total (this is the real cost from the user's perspective)

**Test:** `test_it_reports_how_long_the_call_took()` checks that duration is a number >= 0.

## Guardrails

### G1: API Key Security
The API key must never be printed, logged, or written to any file. It is read only from the `.env` file through `os.getenv()`.

**Enforcement:**
- Use `os.getenv("GEMINI_API_KEY")` to read the key
- Never pass the key to logger or print statements
- The key stays in `.env`; load_dotenv() at the module top handles loading

**Test:** Manual verification at Finish stage - grep staged files for key patterns. Must find nothing.

### G2: Preserve LangSmith Tracing
The `@traceable` decorator above `call_gemini()` must remain unchanged so LangSmith can track tokens and cost.

**Enforcement:**
- Do not modify or move the `@traceable` line
- It reads the usage_metadata dict we return and reports it to LangSmith

**Test:** Visual inspection - the @traceable line stays as-is in gemini_client.py.

### G3: No Changes to Given Files
Only `gemini_client.py` may be modified (the body of `call_gemini()` specifically). All other files must remain unchanged.

**Enforcement:**
- Do not edit handler.py, main.py, ask.py, check.py, ui/, or tests/test_module1.py
- These files are locked and work correctly as-is

**Test:** Manual review during Execution Plan and Code stages.

## Success Criteria

The implementation is complete when:

1. `uv run pytest tests/test_module1.py` - all tests pass (live test skipped without RUN_LIVE=1)
2. `uv run ask.py "What is FinnacleDesk?" --as E012` - prints reply and shows usage with real token counts > 0
3. `uv run check.py` - all 7 checks pass

Each criterion will be verified with real command output.
