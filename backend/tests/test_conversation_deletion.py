from app.database.connection import SessionLocal
from app.services.session_service import create_session
from app.services.conversation_service import (
    create_conversation,
    get_conversation,
    delete_conversation
)


def test_conversation_deletion():
    db = SessionLocal()

    try:
        session = create_session(db)
        conversation = create_conversation(db, session.id)

        conversation_id = conversation.id

        # Delete conversation
        result = delete_conversation(db, conversation)
        assert result is True

        # Verify deletion
        deleted = get_conversation(db, conversation_id)
        assert deleted is None

        # Verify quota is not restored
        db.refresh(session)
        assert session.conversation_count == 1

        print("Conversation deletion successful!")
        print("Conversation quota remains unchanged!")

        db.delete(session)
        db.commit()

    finally:
        db.close()


if __name__ == "__main__":
    test_conversation_deletion()
    print("Conversation deletion test passed!")