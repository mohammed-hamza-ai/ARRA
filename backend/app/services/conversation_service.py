import uuid
from sqlalchemy.orm import Session as DBSession

from app.models.conversation import Conversation
from app.models.session import Session


MAX_CONVERSATIONS = 3


def create_conversation(db: DBSession, session_id: str):
    session = db.query(Session).filter(Session.id == session_id).with_for_update().first()

    if not session:
        return None

    if session.conversation_count >= MAX_CONVERSATIONS:
        return None

    new_conversation = Conversation(
        session_id=session_id,
        thread_id=str(uuid.uuid4())
    )

    try:
        session.conversation_count += 1
        db.add(new_conversation)
        db.commit()
        db.refresh(new_conversation)
        return new_conversation

    except Exception:
        db.rollback()
        raise


def get_conversation(db: DBSession, conversation_id: str):
    return (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )


def get_session_conversations(db: DBSession, session_id: str):
    return (
        db.query(Conversation)
        .filter(Conversation.session_id == session_id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )


def delete_conversation(db: DBSession, conversation: Conversation):
    try:
        # Delete associated messages first
        from app.models.message import Message

        db.query(Message).filter(
            Message.conversation_id == conversation.id
        ).delete(synchronize_session=False)

        # Delete the conversation
        db.delete(conversation)

        db.commit()
        return True

    except Exception:
        db.rollback()
        raise