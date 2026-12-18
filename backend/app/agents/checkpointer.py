import sqlite3
from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver

from app.core.config import settings


checkpoint_path = Path(settings.CHECKPOINT_DATABASE_PATH)
checkpoint_path.parent.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(
    str(checkpoint_path),
    check_same_thread=False
)

checkpointer = SqliteSaver(conn)
checkpointer.setup()