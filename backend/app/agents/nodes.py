from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.config import get_stream_writer

from app.core.config import settings
from app.agents.state import AgentState


llm = ChatGoogleGenerativeAI(
    model=settings.LLM_MODEL,
    google_api_key=settings.GEMINI_API_KEY,
    temperature=0,
    streaming=True
)


def call_llm(state: AgentState):
    writer = get_stream_writer()

    writer({
        "type": "status",
        "message": "Preparing your answer..."
    })

    response = llm.invoke(state["messages"])

    return {
        "messages": [response]
    }