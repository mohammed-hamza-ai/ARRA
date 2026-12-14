from fastapi import FastAPI
from app.database.connection import engine, Base

# Import all models so SQLAlchemy registers them
from app.models.session import Session
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.source import Source


from app.api.session import router as session_router
from app.api.conversation import router as conversation_router
from app.api.message import router as message_router
from app.api.chat import router as chat_router


app = FastAPI(
    title="ARRA",
    description="Agentic Research and Reasoning Assistant",
    version="1.0.0"
)

app.include_router(session_router)
app.include_router(conversation_router)
app.include_router(message_router)
app.include_router(chat_router)



# Create database tables
Base.metadata.create_all(bind=engine)


@app.get("/")
def root():
    return {"message": "Welcome to ARRA"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}