from app.database.connection import Base, engine, SessionLocal
from app.models.session import Session


def test_create_and_retrieve_session():
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        new_session = Session()
        db.add(new_session)
        db.commit()
        db.refresh(new_session)

        retrieved = db.query(Session).filter_by(
            id=new_session.id
        ).first()

        assert retrieved is not None
        assert retrieved.conversation_count == 0
        assert retrieved.message_count == 0

        db.delete(retrieved)
        db.commit()

    finally:
        db.close()

if __name__ == "__main__":
    test_create_and_retrieve_session()
    print("Database test passed!")