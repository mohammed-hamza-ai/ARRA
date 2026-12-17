from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session as DBSession
from pydantic import BaseModel, Field
from langchain_core.messages import HumanMessage
import json

from app.database.connection import get_db
from app.services.session_service import (
    get_session,
    increment_message_count
)
from app.services.conversation_service import get_conversation
from app.services.message_service import create_message, create_sources
from app.agents.graph import graph

router = APIRouter(prefix="/api/chat", tags=["Chat"])

COOKIE_NAME = "arra_session"


class ChatRequest(BaseModel):
    conversation_id: str
    message: str = Field(min_length=1)


def extract_text(content):
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        return "\n".join(
            block["text"]
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )

    return str(content)


@router.post("/")
def send_message(
    data: ChatRequest,
    request: Request,
    db: DBSession = Depends(get_db)
):
    session_id = request.cookies.get(COOKIE_NAME)

    if not session_id:
        raise HTTPException(status_code=401, detail="Session not found")

    session = get_session(db, session_id)

    if not session:
        raise HTTPException(status_code=401, detail="Invalid session")

    conversation = get_conversation(db, data.conversation_id)

    if not conversation or conversation.session_id != session.id:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if not increment_message_count(db, session):
        raise HTTPException(
            status_code=429,
            detail="Message limit reached. Maximum 30 messages allowed."
        )

    user_message = create_message(
        db, conversation.id, "user", data.message
    )

    config = {
        "configurable": {
            "thread_id": conversation.thread_id
        }
    }

    try:
        response = graph.invoke(
            {
                "messages": [HumanMessage(content=data.message)],
                "sources": [],
                "tool_call_count": 0,
                "force_final_answer": False
            },
            config=config
        )

        assistant_message = response["messages"][-1]
        assistant_text = extract_text(assistant_message.content)

        saved_assistant_message = create_message(
            db,
            conversation.id,
            "assistant",
            assistant_text
        )

        sources = response.get("sources", [])

        if sources:
            create_sources(db, saved_assistant_message.id, sources)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Failed to generate assistant response."
        ) from e

    return {
        "user_message_id": user_message.id,
        "assistant_message_id": saved_assistant_message.id,
        "response": assistant_text,
        "sources": sources,
        "remaining_messages": 30 - session.message_count
    }


@router.post("/stream")
def stream_message(
    data: ChatRequest,
    request: Request,
    db: DBSession = Depends(get_db)
):
    session_id = request.cookies.get(COOKIE_NAME)

    if not session_id:
        raise HTTPException(status_code=401, detail="Session not found")

    session = get_session(db, session_id)

    if not session:
        raise HTTPException(status_code=401, detail="Invalid session")

    conversation = get_conversation(db, data.conversation_id)

    if not conversation or conversation.session_id != session.id:
        raise HTTPException(status_code=404, detail="Conversation not found")

    if not increment_message_count(db, session):
        raise HTTPException(
            status_code=429,
            detail="Message limit reached."
        )

    create_message(
        db, conversation.id, "user", data.message
    )

    config = {
        "configurable": {
            "thread_id": conversation.thread_id
        }
    }

    def generate():
        assistant_text = ""
        collected_sources = {}
        
        try:
            yield (
                f"event: status\n"
                f"data: {json.dumps({'message': 'Generating response...'})}\n\n"
            )

            for mode, chunk in graph.stream(
                {
                    "messages": [HumanMessage(content=data.message)],
                    "sources": [],
                    "tool_call_count": 0,
                    "force_final_answer": False
                },
                config=config,
                stream_mode=["messages", "custom", "updates"]
            ):

                # Handle tool updates and send sources immediately
                if mode == "updates":
                    if "tools" in chunk:
                        sources = chunk["tools"].get("sources", [])

                        new_sources = []

                        for source in sources:
                            key = (
                                source.get("source_type"),
                                source.get("url")
                            )

                            if key not in collected_sources:
                                collected_sources[key] = source
                                new_sources.append(source)

                        if new_sources:
                            yield (
                                f"event: sources\n"
                                f"data: {json.dumps(new_sources)}\n\n"
                            )

                    continue

                # Handle progress updates
                if mode == "custom":
                    if chunk.get("type") == "status":
                        yield (
                            f"event: status\n"
                            f"data: {json.dumps({'message': chunk['message']})}\n\n"
                        )

                    continue

                # Handle generated tokens
                if mode == "messages":
                    message_chunk, metadata = chunk

                    if metadata.get("langgraph_node") != "llm":
                        continue

                    content = message_chunk.content

                    if isinstance(content, str):
                        token = content

                    elif isinstance(content, list):
                        token = "".join(
                            block.get("text", "")
                            for block in content
                            if isinstance(block, dict)
                            and block.get("type") == "text"
                        )

                    else:
                        token = ""

                    if token:
                        assistant_text += token

                        yield (
                            f"event: token\n"
                            f"data: {json.dumps({'token': token})}\n\n"
                        )

            # Save the completed assistant response
            saved_message = create_message(
                db,
                conversation.id,
                "assistant",
                assistant_text
            )

            # Persist sources against the completed assistant message
            sources = list(collected_sources.values())

            if sources:
                create_sources(db, saved_message.id, sources)

            # Notify frontend only after persistence succeeds
            yield (
                f"event: done\n"
                f"data: {json.dumps({'assistant_message_id': saved_message.id})}\n\n"
            )

        except Exception:
            db.rollback()

            yield (
                f"event: error\n"
                f"data: {json.dumps({'message': 'Failed to generate response.'})}\n\n"
            )

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        }
    )