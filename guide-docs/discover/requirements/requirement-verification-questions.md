# Requirements Verification Questions - Module 1

## Question 1: Response Text Handling
When Gemini returns a response, how should we handle cases where the response has no text content?

A. Return an empty string `""` for the reply field (recommended)  
B. Return a default message like "No response from AI"  
C. Raise an exception  
D. Other (please describe)

**Why I recommend A:** The docstring says to return `""` if there is none, and handler.py will pass it through without error. This keeps call_gemini() focused on its job: calling the API and returning what comes back.

[Answer]:A

---

## Question 2: Error Retry Scope
Which errors should trigger a retry attempt?

A. All exceptions raised by generate_content() (recommended)  
B. Only specific network/503 errors  
C. All exceptions except authentication errors  
D. Other (please describe)

**Why I recommend A:** The task says "when Gemini is busy," but in practice many transient issues can occur (network, timeouts, rate limits). Retrying on all exceptions is simpler and covers more cases. If the API key is wrong, all 3 attempts will fail quickly and raise GeminiAPIError, which is the correct behavior.

[Answer]:A

---

## Question 3: Duration Measurement
Should the duration include the time spent waiting between retry attempts?

A. Yes, include all wait time (recommended)  
B. No, only count actual API call time  
C. Report both separately  
D. Other (please describe)

**Why I recommend A:** From the user's perspective, if a call takes 5 seconds including retries and waits, that's the real cost. The duration should reflect the total time the function held up the request.

[Answer]:A

---

## Question 4: Exponential Backoff Configuration
The task specifies `wait_exponential(multiplier=1, min=1, max=4)`. Should we follow this exactly?

A. Yes, use those exact parameters (recommended)  
B. Adjust min to 2 seconds for better spacing  
C. Use longer max wait for heavily loaded times  
D. Other (please describe)

**Why I recommend A:** The task gives specific parameters. This creates waits of roughly 1, 2, then 4 seconds. For a service desk, this is a good balance: fast enough for the employee, but respectful to the API.

[Answer]:A

---

## Question 5: LangSmith Metadata Keys
The docstring asks for input_tokens, output_tokens, total_tokens. The @traceable decorator is already set up. Should we use exactly these key names?

A. Yes, use input_tokens, output_tokens, total_tokens (recommended)  
B. Use prompt_tokens, completion_tokens, total_tokens (OpenAI style)  
C. Include both naming styles  
D. Other (please describe)

**Why I recommend A:** The docstring is explicit about the keys to return. handler.py reads `tokens["input_tokens"]` and `tokens["output_tokens"]`, so these exact names are required for the system to work.

[Answer]:A

---

## Question 6: GeminiAPIError Message
When all retries fail, what message should we include in GeminiAPIError?

A. A short message like "Gemini unavailable after 3 attempts" (recommended)  
B. The last exception's full message  
C. Just "API Error" with no details  
D. Other (please describe)

**Why I recommend A:** The task says "a short message," and handler.py logs it. A descriptive but brief message helps with debugging without exposing internal details to the employee.

[Answer]:A

---

## Assumptions

Based on the code I've read, I'm assuming:

1. **The response object structure**: The Gemini client returns an object with `.text` (a string) and `.usage_metadata` (an object with `prompt_token_count`, `candidates_token_count`, `total_token_count` attributes). The test file confirms this structure.

2. **API key handling**: `os.getenv("GEMINI_API_KEY")` will return the key from `.env`. The load_dotenv() call at the top of gemini_client.py ensures this. We won't validate the key ourselves; we'll let the API raise an error if it's missing or wrong.

3. **Timing precision**: Returning duration as a float in seconds (using time.time() or similar) is sufficient. No need for microsecond precision.

4. **Tenacity decorator placement**: I'll use tenacity's `@retry` decorator with the specified stop and wait strategies, applied to an internal helper function so I can still measure total duration including retries.

5. **Thread safety not required**: Since handler.py calls this once per message sequentially, we don't need locks or thread-safe state.

Please confirm these assumptions or let me know if any need adjustment.
