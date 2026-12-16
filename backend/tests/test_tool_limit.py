from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode

from app.agents.state import AgentState
from app.agents.graph import route_after_llm, handle_tool_limit


# Track actual tool executions
executed_calls = []


@tool
def fake_search(query: str) -> str:
    """A fake search tool for testing."""
    executed_calls.append(query)
    return f"Search result for {query}"


fake_tool_node = ToolNode([fake_search])


# Mock LLM: requests one tool call per iteration
def mock_llm(state: AgentState):

    if state.get("force_final_answer", False):
        return {
            "messages": [
                AIMessage(content="Final answer based on available results.")
            ]
        }

    count = state.get("tool_call_count", 0)

    return {
        "messages": [
            AIMessage(
                content="",
                tool_calls=[
                    {
                        "name": "fake_search",
                        "args": {"query": f"query_{count + 1}"},
                        "id": f"call_{count + 1}",
                        "type": "tool_call"
                    }
                ]
            )
        ]
    }


def execute_fake_tools(state: AgentState):

    last_message = state["messages"][-1]
    result = fake_tool_node.invoke(state)

    return {
        "messages": result["messages"],
        "tool_call_count": (
            state.get("tool_call_count", 0)
            + len(last_message.tool_calls)
        )
    }


# Build an isolated test graph
builder = StateGraph(AgentState)

builder.add_node("llm", mock_llm)
builder.add_node("tools", execute_fake_tools)
builder.add_node("limit_reached", handle_tool_limit)

builder.add_edge(START, "llm")

builder.add_conditional_edges(
    "llm",
    route_after_llm,
    {
        "tools": "tools",
        "limit_reached": "limit_reached",
        END: END
    }
)

builder.add_edge("tools", "llm")
builder.add_edge("limit_reached", "llm")

test_graph = builder.compile()


# Run the test
result = test_graph.invoke({
    "messages": [],
    "sources": [],
    "tool_call_count": 0,
    "force_final_answer": False
})


print("Tool executions:", len(executed_calls))
print("Executed queries:", executed_calls)
print("Final counter:", result["tool_call_count"])
print("Force final answer:", result["force_final_answer"])
print("Final response:", result["messages"][-1].content)


# Assertions
assert len(executed_calls) == 3
assert result["tool_call_count"] == 3
assert result["force_final_answer"] is True
assert not result["messages"][-1].tool_calls

print("\nALL TOOL LIMIT TESTS PASSED!")