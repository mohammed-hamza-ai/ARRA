from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.config import get_stream_writer

from app.core.config import settings
from app.agents.state import AgentState
from app.tools import tools


llm = ChatGoogleGenerativeAI(
    model=settings.LLM_MODEL,
    google_api_key=settings.GEMINI_API_KEY,
    temperature=0,
    streaming=True
)

# Bind registered tools to Gemini
llm_with_tools = llm.bind_tools(tools)


def call_llm(state: AgentState):
    """Generate a response or request a tool call."""

    writer = get_stream_writer()

    writer({
        "type": "status",
        "message": "Preparing your answer..."
    })

    if state.get("force_final_answer", False):
        response = llm.invoke(state["messages"])
    else:
        response = llm_with_tools.invoke(state["messages"])

    return {
        "messages": [response]
    }