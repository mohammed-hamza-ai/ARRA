from sqlalchemy.orm import Session as DBSession
from app.models.message import Message
from app.models.source import Source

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


def create_sources(
    db: DBSession,
    message_id: str,
    sources: list[dict]
):
    """Save research sources associated with an assistant message."""

    new_sources = [
        Source(
            message_id=message_id,
            title=source.get("title", "Untitled"),
            url=source.get("url", ""),
            source_type=source.get("source_type", "web"),
            source_metadata=source.get("source_metadata", {})
        )
        for source in sources
    ]

    db.add_all(new_sources)
    db.commit()

    return new_sources