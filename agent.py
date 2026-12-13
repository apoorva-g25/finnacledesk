"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import END, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    tool_results: list[dict]
    input_tokens: int
    output_tokens: int
    total_tokens: int
    reply: str
    pending_tool_calls: list  # Temporary storage for routing


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Create closures that capture session and asker_id
    async def model_step(state: AgentState) -> dict:
        """Call the AI model with the conversation and available tools."""
        tools = await list_tools(session)
        result = await call_model(state["conversation"], tools)
        
        # Return updates to merge into state
        return {
            "conversation": state["conversation"] + [result["content"]],
            "ai_calls": state["ai_calls"] + 1,
            "input_tokens": state["input_tokens"] + result["usage_metadata"]["input_tokens"],
            "output_tokens": state["output_tokens"] + result["usage_metadata"]["output_tokens"],
            "total_tokens": state["total_tokens"] + result["usage_metadata"]["total_tokens"],
            "steps": state["steps"] + [ai_step(state["ai_calls"] + 1, result)],
            "reply": result["text"] if result["text"] else state["reply"],
            "pending_tool_calls": result["tool_calls"],
        }
    
    async def tool_step_impl(state: AgentState, config=None, **kwargs) -> dict:
        """Call the requested tools and add results to the conversation."""
        tool_calls = state["pending_tool_calls"]
        calls_and_results = []
        new_steps = []
        new_tool_results = []
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, asker_id)
                calls_and_results.append((call, result))
                seconds = time.time() - start
                new_steps.append(tool_step(call.name, result, seconds))
                new_tool_results.append({"name": call.name, "data": result})
            except Exception as e:
                calls_and_results.append((call, e))
                seconds = time.time() - start
                new_steps.append(tool_step(call.name, e, seconds))
        
        # Return updates to merge into state
        return {
            "conversation": state["conversation"] + [tool_reply(calls_and_results)],
            "steps": state["steps"] + new_steps,
            "tool_results": state["tool_results"] + new_tool_results,
            "pending_tool_calls": [],
        }
    
    def should_continue(state: AgentState) -> str:
        """Decide whether to continue calling tools or end."""
        # Stop if we've reached the AI call limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Stop if no tools were requested
        if not state["pending_tool_calls"]:
            return END
        
        # Continue to tool step
        return "tool_step"
    
    # Initialize state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "tool_results": [],
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "reply": "",
        "pending_tool_calls": [],
    }
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step_impl)
    graph.set_entry_point("model_step")
    graph.add_conditional_edges("model_step", should_continue)
    graph.add_edge("tool_step", "model_step")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the expected format
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }
