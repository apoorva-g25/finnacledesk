# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Create the retry-decorated helper function
- [x] Define `_do_call(message_text, system_instruction)` inside `call_gemini()`
- [x] Add `@retry` decorator with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)`
- [x] Inside the helper, create the client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `client.models.generate_content()` with:
  - `model=MODEL_NAME`
  - `contents=message_text`
  - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
- [x] Return the response object

**Why a helper function:** The `@retry` decorator handles retries automatically, but we need to measure total duration including retries. By putting the actual API call in a helper, we can time the outer function which includes all retry attempts.

### Step 2: Implement the main call_gemini() function body
- [x] Record start time with `start_time = time.time()`
- [x] Wrap the helper call in a try/except block
- [x] In the try block, call `response = _do_call(message_text, system_instruction)`
- [x] Extract response text: `reply = response.text if hasattr(response, 'text') and response.text else ""`
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`
- [x] Calculate duration: `duration = time.time() - start_time`
- [x] Return the dict with `reply`, `usage_metadata`, and `duration`

**Why this structure:** Recording time at the start and calculating at the end captures the full duration including all retries and waits.

### Step 3: Add error handling
- [x] In the except block, catch all exceptions after retries exhausted
- [x] Raise `GeminiAPIError("Gemini unavailable after 3 attempts")` from the original exception
- [x] This converts any API error into our custom exception that handler.py expects

**Why catch all exceptions:** Tenacity will retry 3 times on any exception. If all 3 fail, we need to convert the final exception into GeminiAPIError so handler.py can show the friendly message to the employee.

### Step 4: Verify the @traceable decorator is unchanged
- [x] Confirm the `@traceable` line above `call_gemini()` has not been modified
- [x] It should still read: `@traceable(run_type="llm", name="gemini_call", metadata={...})`

**Why this matters:** LangSmith reads our returned `usage_metadata` dict and reports the token costs. The decorator must stay as-is to maintain this integration.

## Verification After Each Step

After implementing all steps:
- [x] Read through the code to check it matches the requirements
- [x] Verify only the function body changed, nothing else in the file
- [x] Confirm no API key is printed or logged
- [x] Check that the @traceable line is intact

## Ready to Code

Once you approve this plan, I'll implement these steps in order and tick each checkbox as I complete it.
