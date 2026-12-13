from app.database.connection import SessionLocal
from app.services.session_service import create_session
from app.services.conversation_service import (
    create_conversation,
    get_session_conversations
)


def test_conversation_quota():
    db = SessionLocal()

    try:
        session = create_session(db)

        # Create 3 conversations
        for _ in range(3):
            conversation = create_conversation(db, session.id)
            assert conversation is not None

        # Fourth conversation should be rejected
        rejected = create_conversation(db, session.id)
        assert rejected is None

        conversations = get_session_conversations(db, session.id)
        assert len(conversations) == 3

        print("3-conversation limit enforced successfully!")

        # Clean up
        for conversation in conversations:
            db.delete(conversation)

        db.delete(session)
        db.commit()

    finally:
        db.close()


if __name__ == "__main__":
    test_conversation_quota()
    print("Conversation quota test passed!")