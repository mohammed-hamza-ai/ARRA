from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session as DBSession

from app.database.connection import get_db
from app.services.session_service import (
    get_session,
    increment_message_count
)
from app.services.conversation_service import get_conversation
from app.services.message_service import create_message

from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/chat", tags=["Chat"])

COOKIE_NAME = "arra_session"


class ChatRequest(BaseModel):
    conversation_id: str
    message: str = Field(min_length=1)


@router.post("/")
def send_message(
    data: ChatRequest,
    request: Request,
    db: DBSession = Depends(get_db)
):
    # 1. Validate anonymous session
    session_id = request.cookies.get(COOKIE_NAME)

    if not session_id:
        raise HTTPException(status_code=401, detail="Session not found")

    session = get_session(db, session_id)

    if not session:
        raise HTTPException(status_code=401, detail="Invalid session")

    # 2. Validate conversation ownership
    conversation = get_conversation(db, data.conversation_id)

    if not conversation or conversation.session_id != session.id:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # 3. Reserve message quota
    if not increment_message_count(db, session):
        raise HTTPException(
            status_code=429,
            detail="Message limit reached. Maximum 30 messages allowed."
        )

    # 4. Save user message
    user_message = create_message(
        db,
        conversation.id,
        "user",
        data.message
    )

    return {
        "message": "User message received successfully",
        "message_id": user_message.id,
        "remaining_messages": 30 - session.message_count
    }