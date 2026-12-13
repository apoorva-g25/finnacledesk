# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**What:** Fill in `refusal_for(text, asker_id)` function.

**How:** Use `re.findall(r'\b[Ee]\d{3}\b', text)` to find all staff IDs in the message. If any ID found (after converting to uppercase) doesn't match the asker's ID, return `{"title": "Access denied", "reason": "You can only ask about your own expense claims."}`. Otherwise return `None`.

**Test:** Unit tests in `test_module3b.py` check various refusal cases and allowed cases.

---

### 2. `agent.py`
**What:** Fill in `answer(session, text, asker_id)` function with a LangGraph StateGraph.

**How:**
- Define a `TypedDict` for state with: `conversation` (list of Content), `steps` (list), `ai_calls` (int), `tool_results` (list), `input_tokens`, `output_tokens`, `total_tokens`, `reply` (str)
- Create a `StateGraph` with two nodes: `model_step` and `tool_step`
- **model_step**: Call `list_tools(session)` and `call_model(state["conversation"], tools)`, append the model's Content to conversation, increment `ai_calls`, add token counts, add an `ai_step()`, and if there's reply text, store it in `state["reply"]`
- **tool_step**: For each tool call from the model's response, call `call_tool(session, name, args, asker_id)`, collect results, append `tool_reply()` to conversation, add `tool_step()` entries, and append to `tool_results`
- **routing edge**: After model_step, if `ai_calls >= MAX_AI_CALLS` or no tool_calls, go to END. Otherwise go to tool_step. After tool_step, always go back to model_step
- Initialize conversation with the user's message: `[types.Content(role="user", parts=[types.Part(text=text)])]`
- Compile and invoke the graph, return the final state with the required fields

**Test:** Unit tests check tool calling, step order, token accumulation, and the 4-call limit. Integration tests via ask.py check real behavior.

---

## Tests to Write

No new test files needed. The locked test file `tests/test_module3b.py` already contains all required tests:
- Guard refusal logic (parametrized tests for various staff IDs)
- Guard allows own ID or no ID
- Agent calls tools and answers
- Steps are in order
- Token counts accumulate
- Agent stops after 4 AI calls
- Two messages in a row through the chat route

---

## What Will Not Be Done

The following features are part of the full FinnacleDesk build but are not included in this module:

- **Conversation memory**: Messages are independent; no history is kept between them
- **Questions back to the user**: The agent doesn't ask clarifying questions
- **YAML allow-list**: No configuration file for which tools employees can use
- **Structured logging**: Basic logging only, not detailed trace output
- **Retry logic for specific tool failures**: Tool errors go to the model once; no automatic retry
