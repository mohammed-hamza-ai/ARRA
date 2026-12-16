from langgraph.graph import StateGraph, START, END
from app.agents.state import AgentState
from app.agents.nodes import call_llm
from app.agents.checkpointer import checkpointer

builder = StateGraph(AgentState)

builder.add_node("llm", call_llm)

builder.add_edge(START, "llm")
builder.add_edge("llm", END)

graph = builder.compile(checkpointer=checkpointer)