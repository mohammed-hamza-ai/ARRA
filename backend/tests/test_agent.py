from langchain_core.messages import HumanMessage
from app.agents.graph import graph
import uuid

# Unique thread ID for this test
thread_id = str(uuid.uuid4())

config = {
    "configurable": {
        "thread_id": thread_id
    }
}

# First message
response1 = graph.invoke(
    {"messages": [HumanMessage(content="My name is Alex.")]},
    config=config
)

print("\nFirst response:")
print(response1["messages"][-1].content)

# Second message in the same conversation
response2 = graph.invoke(
    {"messages": [HumanMessage(content="What is my name?")]},
    config=config
)

print("\nSecond response:")
print(response2["messages"][-1].content)