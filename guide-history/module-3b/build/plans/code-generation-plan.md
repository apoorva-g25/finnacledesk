# Code Generation Plan - Module 3b

# Code Generation Plan - Module 3b

## Step 1: Implement guard.refusal_for()
- [x] Import `re` module at the top of guard.py
- [x] Use `re.findall(r'\b[Ee]\d{3}\b', text)` to extract all staff IDs from the message
- [x] Convert extracted IDs to uppercase for comparison
- [x] Convert asker_id to uppercase for comparison
- [x] If any extracted ID doesn't match asker_id, return `{"title": "Access denied", "reason": "You can only ask about your own expense claims."}`
- [x] If no IDs found, or all IDs match asker_id, return `None`

## Step 2: Set up agent.py imports and state
- [x] Import required modules: `re`, `time`, `typing` (TypedDict), `langgraph.graph` (StateGraph, END), `google.genai.types`, `mcp.ClientSession`
- [x] Import from model_tools: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`
- [x] Define `AgentState` TypedDict with fields: `conversation` (list), `steps` (list), `ai_calls` (int), `tool_results` (list), `input_tokens` (int), `output_tokens` (int), `total_tokens` (int), `reply` (str)

## Step 3: Implement model_step function
- [x] Define async function `model_step(state: AgentState) -> AgentState`
- [x] Call `await list_tools(session)` to get available tools (session will be passed via closure)
- [x] Call `await call_model(state["conversation"], tools)` to get the model's response
- [x] Append the response's `content` to `state["conversation"]`
- [x] Increment `state["ai_calls"]` by 1
- [x] Add response's token counts to `state["input_tokens"]`, `state["output_tokens"]`, `state["total_tokens"]`
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] If response has `text`, store it in `state["reply"]`
- [x] Store `tool_calls` in state temporarily for the routing edge to check
- [x] Return updated state

## Step 4: Implement tool_step function
- [x] Define async function `tool_step(state: AgentState) -> AgentState`
- [x] Get the pending `tool_calls` from state
- [x] For each tool call, call `await call_tool(session, call.name, call.args, asker_id)` with error handling
- [x] Measure time for each tool call with `time.time()`
- [x] Collect results as list of (call, result_or_exception) tuples
- [x] Append `tool_reply(calls_and_results)` to `state["conversation"]`
- [x] For each tool call, append `tool_step(name, result, seconds)` to `state["steps"]`
- [x] For each successful tool call, append `{"name": name, "data": result}` to `state["tool_results"]`
- [x] Return updated state

## Step 5: Implement routing edge function
- [x] Define function `should_continue(state: AgentState) -> str`
- [x] If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`
- [x] Get pending `tool_calls` from state
- [x] If no tool calls requested (empty list), return `END`
- [x] Otherwise return `"tool_step"` to continue the loop
- [x] This function only returns a string; it must not modify state

## Step 6: Implement answer() function with StateGraph
- [x] Define async function `answer(session: ClientSession, text: str, asker_id: str) -> dict`
- [x] Create closures for model_step and tool_step that capture session and asker_id
- [x] Initialize state with: empty conversation, empty steps, 0 ai_calls, empty tool_results, 0 tokens, empty reply
- [x] Add user's message to conversation: `types.Content(role="user", parts=[types.Part(text=text)])`
- [x] Create `StateGraph(AgentState)`
- [x] Add nodes: `graph.add_node("model_step", model_step_closure)` and `graph.add_node("tool_step", tool_step_closure)`
- [x] Set entry point: `graph.set_entry_point("model_step")`
- [x] Add conditional edge from model_step: `graph.add_conditional_edges("model_step", should_continue)`
- [x] Add edge from tool_step back to model_step: `graph.add_edge("tool_step", "model_step")`
- [x] Compile: `app = graph.compile()`
- [x] Invoke: `final_state = await app.ainvoke(initial_state)`
- [x] Return dict with: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Step 7: Run tests and verify
- [x] Run `uv run pytest tests/test_module3b.py` and confirm all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify only EXP-0033 is mentioned
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI/tool calls
- [x] Run `uv run check.py` and verify all checks pass
