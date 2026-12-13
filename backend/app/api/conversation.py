from fastapi import APIRouter, Depends, Request, HTTPException
from sqlalchemy.orm import Session as DBSession

from app.database.connection import get_db
from app.services.session_service import get_session
from app.services.conversation_service import create_conversation
from app.services.conversation_service import get_session_conversations
from app.services.conversation_service import get_conversation
from app.services.conversation_service import delete_conversation

router = APIRouter(prefix="/api/conversations", tags=["Conversations"])

COOKIE_NAME = "arra_session"


@router.post("/")
def create_new_conversation(
    request: Request,
    db: DBSession = Depends(get_db)
):
    session_id = request.cookies.get(COOKIE_NAME)

    if not session_id:
        raise HTTPException(status_code=401, detail="Session not found")

    session = get_session(db, session_id)

    if not session:
        raise HTTPException(status_code=401, detail="Invalid session")

    conversation = create_conversation(db, session.id)

    if not conversation:
        raise HTTPException(
            status_code=403,
            detail="Conversation limit reached"
        )

    return {
        "conversation_id": conversation.id,
        "thread_id": conversation.thread_id,
        "title": conversation.title
    }



@router.get("/")
def list_conversations(
    request: Request,
    db: DBSession = Depends(get_db)
):
    session_id = request.cookies.get(COOKIE_NAME)

    if not session_id:
        raise HTTPException(status_code=401, detail="Session not found")

    session = get_session(db, session_id)

    if not session:
        raise HTTPException(status_code=401, detail="Invalid session")

    conversations = get_session_conversations(db, session.id)

    return [
        {
            "conversation_id": conversation.id,
            "title": conversation.title,
            "created_at": conversation.created_at,
            "updated_at": conversation.updated_at
        }
        for conversation in conversations
    ]


@router.get("/{conversation_id}")
def retrieve_conversation(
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
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    return {
        "conversation_id": conversation.id,
        "thread_id": conversation.thread_id,
        "title": conversation.title,
        "created_at": conversation.created_at,
        "updated_at": conversation.updated_at
    }


@router.delete("/{conversation_id}")
def remove_conversation(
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

    delete_conversation(db, conversation)

    return {"message": "Conversation deleted successfully"}