from app.database.connection import SessionLocal
from app.services.message_service import create_message

from app.models.session import Session
from app.models.conversation import Conversationa
from app.models.message import Message
from app.models.source import Source

CONVERSATION_ID = "69b10521-99d4-43f3-b041-754735cbffb5"

db = SessionLocal()

try:
    create_message(db, CONVERSATION_ID, "user", "What is machine learning?")
    create_message(db, CONVERSATION_ID, "assistant", "Machine learning is a branch of AI.")

    print("Test messages inserted successfully!")

finally:
    db.close()