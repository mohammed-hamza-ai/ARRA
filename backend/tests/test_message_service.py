from app.database.connection import SessionLocal
from app.services.session_service import create_session
from app.services.conversation_service import create_conversation
from app.services.message_service import (
    create_message,
    get_conversation_messages
)


def test_message_service():
    db = SessionLocal()

    try:
        session = create_session(db)
        conversation = create_conversation(db, session.id)

        # Create sample messages
        create_message(
            db, conversation.id, "user", "What is machine learning?"
        )

        create_message(
            db, conversation.id, "assistant", "Machine learning is a branch of AI."
        )

        # Retrieve messages
        messages = get_conversation_messages(db, conversation.id)

        assert len(messages) == 2
        assert messages[0].role == "user"
        assert messages[1].role == "assistant"

        print("Message creation and retrieval successful!")

        # Cleanup
        from app.services.conversation_service import delete_conversation
        delete_conversation(db, conversation)

        db.delete(session)
        db.commit()

    finally:
        db.close()


if __name__ == "__main__":
    test_message_service()
    print("Message service test passed!")