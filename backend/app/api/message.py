from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session as DBSession

from app.database.connection import get_db
from app.services.session_service import get_session
from app.services.conversation_service import get_conversation
from app.services.message_service import get_conversation_messages
from app.models.source import Source

router = APIRouter(prefix="/api/conversations", tags=["Messages"])

COOKIE_NAME = "arra_session"


@router.get("/{conversation_id}/messages")
def get_messages(
    conversation_id: str,
    request: Request,
    db: DBSession = Depends(get_db)
):
    session_id = request.cookies.get(COOKIE_NAME)

    if not session_id:
        raise HTTPException(status_code=401, detail="Session not found")

    session = get_session(db, session_id)

    if not session:
        raise HTTPException(status_code=401, detail="Invalid session")

    conversation = get_conversation(db, conversation_id)

    if not conversation or conversation.session_id != session.id:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = get_conversation_messages(db, conversation_id)

    result = []

    for message in messages:
        sources = db.query(Source).filter(
            Source.message_id == message.id
        ).all()

        result.append({
            "id": message.id,
            "role": message.role,
            "content": message.content,
            "created_at": message.created_at,
            "sources": [
                {
                    "title": source.title,
                    "url": source.url,
                    "source_type": source.source_type,
                    "source_metadata": source.source_metadata
                }
                for source in sources
            ]
        })

    return result