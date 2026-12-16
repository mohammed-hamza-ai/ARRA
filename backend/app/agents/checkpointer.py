import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver

# Create a persistent SQLite connection
conn = sqlite3.connect(
    "checkpoints.db",
    check_same_thread=False
)

# Initialize the checkpointer
checkpointer = SqliteSaver(conn)

# Create the required database tables
checkpointer.setup()