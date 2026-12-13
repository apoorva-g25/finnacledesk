# Requirements Verification Questions - Module 3b

## 1. Staff ID Pattern Matching
When the guard checks for another employee's staff ID, should it match patterns anywhere in the text, or only as whole words?

**Example:** Should "Show E012" be caught, or only "E012" with word boundaries?

A. Match anywhere in text (simple substring search)  
B. Match only as whole words with boundaries (e.g., using `\bE\d{3}\b` pattern) [RECOMMENDED]  
C. Match with flexible spacing (e.g., "E 012" or "E-012")  
D. Other (please describe)

**Why B is recommended:** Staff IDs are formal identifiers and are always written as one word. Word boundaries prevent false matches in longer strings.

[Answer]:B

---

## 2. Case Sensitivity for Staff IDs
Should the guard treat "E012", "e012", and "E012" all as the same staff ID?

A. Yes, treat upper and lower case as the same (case-insensitive) [RECOMMENDED]  
B. No, only match exact case (uppercase "E" followed by digits)  
C. Accept both but warn about incorrect format  
D. Other (please describe)

**Why A is recommended:** The task description says "people may type them in lower case too (e012)", and users shouldn't be blocked for capitalization differences.

[Answer]:A

---

## 3. Multiple Staff IDs in One Message
If someone asks "Compare E012's claims with E015's claims" (two other employees), should the guard:

A. Refuse if ANY staff ID other than the asker's is found [RECOMMENDED]  
B. Refuse only if ALL staff IDs are other employees  
C. Allow if at least one is the asker's own ID  
D. Other (please describe)

**Why A is recommended:** The requirement says "a question about another employee's claims is refused", and asking about multiple people still violates privacy.

[Answer]:A

---

## 4. Agent Loop Control
When the agent reaches MAX_AI_CALLS (4 calls), should it:

A. Stop immediately and return whatever reply text the model provided so far (even if empty) [RECOMMENDED]  
B. Stop and return a default message like "I need more steps to answer this"  
C. Make one final AI call without tools to get a closing statement  
D. Other (please describe)

**Why A is recommended:** The test expects `reply: ""` when stopped at the limit without a final answer, and the success criteria say the agent "stops after 4 AI calls", not "makes 5 calls."

[Answer]:Stop, even if there is no reply yet. The given handler.py turns an empty reply into 'Please contact the Finance team'.

---

## 5. Tool Call Error Handling
If a tool call fails (raises an error), should the agent:

A. Pass the error back to the model in the tool response, so it can try again or answer differently [RECOMMENDED]  
B. Stop immediately and return an error message to the user  
C. Retry the same tool call automatically  
D. Other (please describe)

**Why A is recommended:** The model may be able to work around the error or explain it. The given `tool_reply()` already handles errors by wrapping them in `{"error": str(result)}`.

[Answer]:Tell the model. The given tool_reply() and tool_step() already handle a failed tool.

---

## 6. State Structure for LangGraph
What fields should the agent's state TypedDict contain?

A. `conversation` (list of Content), `steps`, `ai_calls`, `tool_results`, `tokens` (input, output, total), `reply` [RECOMMENDED]  
B. Only `messages` and `reply`  
C. Everything in A plus `should_continue` flag  
D. Other (please describe)

**Why A is recommended:** The return dict needs `reply`, `steps`, `ai_calls`, token counts and `tool_results`. The state must track the conversation for `call_model()`, and accumulate these values as the graph runs.

[Answer]:A

---

## Assumptions

1. **LangGraph version 1.2.16 is correct:** The task says to use the pinned version. I will verify on PyPI if needed, but assume it's correct unless proven otherwise.

2. **The routing edge checks both AI call count and tool requests:** The agent should end if either (a) the model provides a text answer without requesting tools, or (b) MAX_AI_CALLS is reached.

3. **The given helper functions work as documented:** I will use `list_tools()`, `call_model()`, `call_tool()`, `tool_reply()`, `ai_step()` and `tool_step()` exactly as model_tools.py exports them.

4. **Staff IDs always follow the pattern E followed by 3 digits:** Based on employees.csv, all staff IDs are uppercase E plus exactly three digits (E012, E013, etc.).

5. **The refusal title and reason should be human-readable:** The guard returns these to the user via the chat interface, so they should be clear English, not technical jargon.

6. **Tool results are JSON data, not strings:** The MCP server returns JSON that model_tools.py parses into Python data structures (lists, dicts). I'll store these directly in `tool_results` as `{"name": ..., "data": ...}`.
