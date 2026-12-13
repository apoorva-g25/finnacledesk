# Requirements - Module 3b: Guard and Agent

## Goal
Add a guard that blocks questions about other employees' data before any AI call, and an agent that lets the AI model choose which tools to call in a controlled loop.

## Functional Requirements

### FR1: Guard - Privacy Enforcement
The guard checks incoming messages for staff IDs (pattern: `E` or `e` followed by three digits, as whole words). If a message names any staff ID other than the asker's own ID, the guard returns a refusal with a human-readable title and reason. The message never reaches the AI model or any tool.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a dict with `title` and `reason`. The handler's response has a refusal step and no AI or tool steps.

### FR2: Guard - Allow Own ID and No ID
Messages that name no staff ID, or only the asker's own ID (in any case), are not refused. They proceed to the agent.

**Test:** `guard.refusal_for("What is my meal limit?", "E017")` returns `None`. `guard.refusal_for("Show me E017's claims", "E017")` returns `None`.

### FR3: Agent - Tool-Calling Loop
The agent is a LangGraph StateGraph with two steps (nodes) and one routing edge. The model step calls the AI model with the conversation and available tools. If the model requests tools, the tool step calls each one with the asker's ID in metadata, then the edge routes back to the model step. If the model provides a text answer without requesting tools, the edge ends the graph.

**Test:** A message that needs one tool (like "What is my last claim?") makes 2 AI calls: one to request the tool, one to answer after the tool runs. The result includes both `ai` and `tool` steps.

### FR4: Agent - Hard Limit on AI Calls
The agent stops after at most `MAX_AI_CALLS` (4) calls to the AI model, even if the model keeps requesting tools. If stopped at the limit, the reply is whatever text the model provided in its last response (empty string if it only requested tools).

**Test:** A fake model that requests tools 100 times is stopped after 4 AI calls. `result["ai_calls"] == 4`.

### FR5: Agent - Return Steps in Order
The agent returns its steps (the "What I did" lines) in the order they happened: each AI call, then any tool calls it triggered, then the next AI call, and so on. Use the given `ai_step()` and `tool_step()` helpers.

**Test:** After one tool call, `[s["kind"] for s in result["steps"]]` is `["ai", "tool", "ai"]`.

### FR6: Agent - Return Usage and Results
The agent returns the final reply text, total AI calls, summed token counts (input, output, total), and a list of tool results (each with `name` and `data`).

**Test:** After one tool call with 100 input tokens and 20 output tokens per AI call, the result has `input_tokens: 200`, `output_tokens: 40`, `total_tokens: 240`.

## Guardrails

### GR1: Privacy Protection (Code-Enforced)
The guard uses a regular expression to find staff IDs: `\b[Ee]\d{3}\b`. This matches staff IDs in any case, as whole words only. The check runs in `guard.refusal_for()` before `agent.answer()` is called, so a refused message makes zero AI calls and zero tool calls. This guardrail cannot be bypassed by a prompt, because the check is in Python code that runs before the model sees anything.

**Test:** `handler.handle({"text": "Show me E012's claims"}, {"employee_id": "E017"})` returns a response where `response["refusal"]` exists, and the usage shows 0 AI calls.

### GR2: Cost and Loop Protection (Code-Enforced)
The routing edge in the agent counts AI calls in state and ends the graph when `state["ai_calls"] >= MAX_AI_CALLS`, regardless of whether the model is still requesting tools. This hard limit is checked in code every time the edge runs, so a confused or malicious model cannot loop indefinitely. The limit is set to 4, balancing capability (most questions need 1-3 tool calls) with cost control.

**Test:** A model that never stops requesting tools is halted after exactly 4 AI calls. The agent returns a result with `ai_calls == 4` even though the model asked for more.

## How Requirements Are Tested

1. **Unit tests in `tests/test_module3b.py`**: The guard tests check refusal logic with various staff IDs. The agent tests use a fake model to control tool requests and verify call counts, step order, and token accumulation.

2. **Integration tests via `ask.py`**: Success criterion 2 checks that a handbook question cites the right rule. Criterion 3 checks that an expense question mentions only the asker's claim. Criterion 4 checks that a refused question makes no AI or tool calls.

3. **Code quality check with `check.py`**: Verifies imports, type hints, docstrings, and that no secrets are committed.

4. **Manual route test**: The locked test file includes `test_two_messages_in_a_row_through_the_chat_page`, which sends two messages through the FastAPI route to ensure MCP connections are properly managed.
