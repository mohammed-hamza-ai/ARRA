import uuid
from sqlalchemy import Column, String, ForeignKey, JSON
from app.database.connection import Base


class Source(Base):
    __tablename__ = "sources"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    message_id = Column(String, ForeignKey("messages.id"), nullable=False)
    title = Column(String, nullable=False)
    url = Column(String, nullable=False)
    source_type = Column(String, nullable=False)
    source_metadata = Column("metadata", JSON, nullable=True)