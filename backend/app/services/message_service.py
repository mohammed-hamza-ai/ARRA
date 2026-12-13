from sqlalchemy.orm import Session as DBSession
from app.models.message import Message


def create_message(
    db: DBSession,
    conversation_id: str,
    role: str,
    content: str
):
    new_message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content
    )

    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    return new_message


def get_conversation_messages(
    db: DBSession,
    conversation_id: str
):
    return (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
        .all()
    )