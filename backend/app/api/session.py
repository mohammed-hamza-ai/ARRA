from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session as DBSession

from app.database.connection import get_db
from app.services.session_service import create_session, get_session
from app.core.config import settings

router = APIRouter(prefix="/api/session", tags=["Session"])

COOKIE_NAME = "arra_session"


@router.get("/")
def get_or_create_session(
    request: Request,
    response: Response,
    db: DBSession = Depends(get_db)
):
    session_id = request.cookies.get(COOKIE_NAME)

    session = None

    if session_id:
        session = get_session(db, session_id)

    if not session:
        session = create_session(db)

    response.set_cookie(
        key=COOKIE_NAME,
        value=session.id,
        httponly=True,
        secure=settings.COOKIE_SECURE,
        samesite="lax",
        max_age=60 * 60 * 24 * 365
    )

    return {
        "session_id": session.id,
        "conversation_count": session.conversation_count,
        "message_count": session.message_count
    }