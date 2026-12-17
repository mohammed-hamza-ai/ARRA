from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
import json
from langgraph.config import get_stream_writer

from app.agents.state import AgentState
from app.agents.nodes import call_llm
from app.agents.checkpointer import checkpointer
from app.tools import tools


MAX_TOOL_CALLS = 15


def route_after_llm(state: AgentState):
    """Decide whether to execute tools or finish the response."""

    last_message = state["messages"][-1]

    if not last_message.tool_calls:
        return END

    current_count = state.get("tool_call_count", 0)
    requested_count = len(last_message.tool_calls)

    if current_count + requested_count > MAX_TOOL_CALLS:
        return "limit_reached"

    return "tools"


def execute_tools(state: AgentState):
    """Execute search tools, collect sources and update the call counter."""

    current_count = state.get("tool_call_count", 0)
    last_message = state["messages"][-1]

    writer = get_stream_writer()

    for tool_call in last_message.tool_calls:
        tool_name = tool_call["name"]

        if tool_name == "search_web":
            writer({
                "type": "status",
                "message": "Searching the web..."
            })

        elif tool_name == "search_academic":
            writer({
                "type": "status",
                "message": "Searching academic papers..."
            })
    result = tool_node.invoke(state)

    writer({
        "type": "status",
        "message": "Reviewing retrieved sources..."
    })

    collected_sources = []

    for message in result["messages"]:
        content = message.content

        if isinstance(content, dict):
            collected_sources.extend(content.get("sources", []))

        elif isinstance(content, str):
            try:
                parsed_content = json.loads(content)
                if isinstance(parsed_content, dict):
                    collected_sources.extend(
                        parsed_content.get("sources", [])
                    )
            except json.JSONDecodeError:
                continue

    return {
        "messages": result["messages"],
        "sources": state.get("sources", []) + collected_sources,
        "tool_call_count": current_count + len(last_message.tool_calls)
    }


def handle_tool_limit(state: AgentState):
    """Tell the LLM that the search limit has been reached."""

    from langchain_core.messages import ToolMessage

    last_message = state["messages"][-1]

    return {
        "messages": [
            ToolMessage(
                content="The maximum of 3 search tool calls has been reached. Answer using the information already available. Do not request additional searches.",
                tool_call_id=tool_call["id"]
            )
            for tool_call in last_message.tool_calls
        ],
        "force_final_answer": True
    }


builder = StateGraph(AgentState)

# Register nodes
tool_node = ToolNode(tools)

builder.add_node("llm", call_llm)
builder.add_node("tools", execute_tools)
builder.add_node("limit_reached", handle_tool_limit)

# Define workflow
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

graph = builder.compile(checkpointer=checkpointer)