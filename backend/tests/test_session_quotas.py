from app.database.connection import SessionLocal
from app.services.session_service import (
    create_session,
    can_create_conversation,
    can_send_message,
    increment_conversation_count,
    increment_message_count
)


def test_session_quotas():
    db = SessionLocal()

    try:
        session = create_session(db)

        # Test conversation limit
        for _ in range(3):
            assert increment_conversation_count(db, session) is True

        assert can_create_conversation(session) is False
        assert increment_conversation_count(db, session) is False

        # Test message limit
        for _ in range(30):
            assert increment_message_count(db, session) is True

        assert can_send_message(session) is False
        assert increment_message_count(db, session) is False

        print("Conversation quota test passed!")
        print("Message quota test passed!")

        db.delete(session)
        db.commit()

    finally:
        db.close()


if __name__ == "__main__":
    test_session_quotas()
    print("All quota tests passed!")