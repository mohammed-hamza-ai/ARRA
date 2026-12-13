from app.database.connection import SessionLocal
from app.services.session_service import create_session, get_session


def test_session_service():
    db = SessionLocal()

    try:
        # Create a session
        new_session = create_session(db)
        print("Created session:", new_session.id)

        # Retrieve the session
        retrieved = get_session(db, new_session.id)

        assert retrieved is not None
        assert retrieved.id == new_session.id

        print("Session retrieval successful!")

        # Clean up test data
        db.delete(retrieved)
        db.commit()

    finally:
        db.close()


if __name__ == "__main__":
    test_session_service()
    print("Session service test passed!")