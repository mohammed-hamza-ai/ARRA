from sqlalchemy.orm import Session as DBSession
from app.models.session import Session
from sqlalchemy import update

MAX_CONVERSATIONS = 3
MAX_MESSAGES = 30


def create_session(db: DBSession):
    new_session = Session()
    db.add(new_session)
    db.commit()
    db.refresh(new_session)
    return new_session


def get_session(db: DBSession, session_id: str):
    return db.query(Session).filter(Session.id == session_id).first()


def can_create_conversation(session: Session):
    return session.conversation_count < MAX_CONVERSATIONS


def can_send_message(session: Session):
    return session.message_count < MAX_MESSAGES


def increment_conversation_count(db: DBSession, session: Session):
    if not can_create_conversation(session):
        return False

    session.conversation_count += 1
    db.commit()
    db.refresh(session)
    return True


def increment_message_count(db: DBSession, session: Session):
    result = db.execute(
        update(Session)
        .where(
            Session.id == session.id,
            Session.message_count < MAX_MESSAGES
        )
        .values(message_count=Session.message_count + 1)
    )

    db.commit()

    if result.rowcount == 0:
        return False

    db.refresh(session)
    return True