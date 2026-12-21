# ARRA — Agentic Research and Reasoning Assistant

An AI-powered research assistant built around stateful agent orchestration, external information retrieval and conversational workflows.

ARRA is designed to handle research-oriented queries by combining large language models with external search capabilities and structured agent execution.

Rather than relying on a conventional prompt-and-response architecture, ARRA uses LangGraph to manage agent state, conditional routing and tool execution.

The application provides access to web and academic search capabilities, streams responses to the frontend and maintains conversation state through persistent storage.

## Key Features

### 1. Agentic Research Workflow

- Built around a single LangGraph agent.
- Uses conditional routing to manage agent execution.
- Integrates Google's Gemini models for language understanding and generation.
- Supports tool selection based on the agent's decisions.
- Separates LLM execution from external tool execution.

### 2. Research and Information Retrieval

- Web search integration for retrieving external information.
- Academic search integration for research-oriented queries.
- Tool execution based on agent decisions.
- Combines external search results with LLM-generated responses.
- Provides citations alongside generated answers.

### 3. Conversation Management

- Anonymous session management using session cookies.
- Persistent conversation storage.
- Supports multiple conversations.
- Maintains conversation messages independently of agent execution.
- Tracks usage through persistent counters.

### 4. Stateful Agent Execution

- Uses LangGraph for workflow orchestration.
- Maintains conversation state during agent execution.
- Supports conditional routing between workflow nodes.
- Integrates SQLite-backed LangGraph checkpointing.
- Persists execution state across sessions.

### 5. Streaming Responses

Uses Server-Sent Events (SSE) to provide incremental updates to the frontend.

Streaming events include:
- Agent status updates.
- Tool execution updates.
- Generated response tokens.
- Final citations.
- Workflow completion status.

### 6. Application Controls

- Usage quota enforcement.
- IP-based rate limiting.
- Pydantic-based request validation.
- Anonymous session tracking.
- Persistent usage counters.

## Architecture

ARRA follows a modular architecture separating frontend interaction, API handling, conversation persistence, agent orchestration, external tools and execution-state management.

Excalidraw: https://github.com/mohammed-hamza-ai/ARRA/blob/main/docs/architecture/architecture.excalidraw
Image: https://github.com/mohammed-hamza-ai/ARRA/blob/main/docs/architecture/architecture.png

The architecture distinguishes between application data storage and agent checkpoint persistence.

### System Architecture

The architecture consists of the following major components:

| Component | Responsibility |
|---|---|
| React Frontend | Chat interface, conversation management and source/citation presentation |
| FastAPI Backend | API handling, session management, validation and application controls |
| SQLite Database | Anonymous sessions, usage counters, conversations and messages |
| LangGraph Agent | Conversation state, workflow execution and conditional routing |
| LLM Node | Language model interaction and tool decision-making |
| Web Search | External web information retrieval |
| Academic Search | Academic and research information retrieval |
| Gemini | Language model provider |
| LangGraph Checkpointer | Persistent agent execution state |
| SSE | Streaming agent updates and generated responses |

### Agent Workflow

The LangGraph agent manages the research workflow.

At a high level:

1. The user submits a query through the React frontend.
2. FastAPI handles the request and session context.
3. The LangGraph agent processes the request.
4. The LLM determines whether external tools are required.
5. The agent routes execution to web search or academic search when appropriate.
6. Tool results are returned to the agent.
7. The LLM generates the final response.
8. FastAPI streams the answer and associated citations to the frontend.

### Persistence Architecture

ARRA uses separate persistence mechanisms for different responsibilities.

**SQLite Application Database**

Stores:
- Anonymous sessions.
- Usage counters.
- Conversations.
- Messages.

SQLAlchemy ORM is used for database interaction.

**LangGraph Checkpointing**

SQLite-backed checkpointing maintains agent execution state independently of the application's conversation storage.

**Planned Semantic Memory**

Conversation-message indexing through ChromaDB is planned as a future extension. It is not yet part of the implemented conversation workflow.

## Design Decisions

### Single-agent architecture

ARRA currently uses a single-agent architecture rather than distributing responsibilities across multiple specialized agents.

LangGraph provides workflow orchestration, state management and conditional routing within this architecture.

### Separation of application and agent state

Conversation persistence and agent checkpointing serve different purposes.

The application database manages sessions, conversations, messages and usage information, while LangGraph checkpointing persists workflow execution state.

### Tool-based information retrieval

External information retrieval is handled through dedicated tools rather than embedding search logic directly into the LLM interaction.

This separates information retrieval from language generation and allows the agent to decide when external information is necessary.

### Streaming architecture

SSE allows the frontend to receive intermediate execution updates instead of waiting for the entire workflow to finish.

This provides visibility into agent execution and improves the interactive experience.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React |
| Backend | Python, FastAPI |
| Agent Orchestration | LangGraph |
| Language Model | Google Gemini |
| External Search | Web Search, Academic Search |
| Database | SQLite |
| ORM | SQLAlchemy |
| Validation | Pydantic |
| Agent Persistence | LangGraph Checkpointing, SQLite |
| Communication | HTTP/REST, Server-Sent Events |
| Deployment | Ubuntu VPS, Nginx, Uvicorn, systemd |

## Limitations

ARRA is an evolving project. The following are current architectural limitations and areas for improvement.

### 1. No Semantic Conversation Retrieval Yet

Although conversation messages are persisted in SQLite, automatic conversation indexing and semantic retrieval have not yet been implemented.

Consequently:
- Previous conversations are stored but not automatically indexed for semantic retrieval.
- ChromaDB-based conversation memory is not yet integrated into the agent workflow.
- Retrieving relevant information from older conversations through embeddings remains future work.

### 2. Single-Agent Architecture

ARRA currently relies on one agent to manage the research workflow.

It does not yet implement:
- Specialized research agents.
- Multi-agent collaboration.
- Delegation between independent agents.
- Parallel agent execution.

### 3. External Search Dependency

Research capabilities depend on external search services.

Search availability, response quality, latency and API quotas can affect the overall research experience.

### 4. LLM Dependency

The application relies on Google's Gemini models for language generation and reasoning.

Model availability, API limits, response latency and provider reliability can affect execution.

### 5. Anonymous Session Model

The current architecture uses anonymous session cookies rather than a full user-account system.

This limits the availability of features such as persistent user identities and account-based personalization.

### 6. Research Evaluation

The quality of generated research responses depends on the language model and external search results.

Further systematic evaluation is required to measure:
- Factual accuracy.
- Citation relevance.
- Search result quality.
- Response consistency.
- Overall research reliability.

## Current Development Status

| Feature | Status |
|---|---|
| React frontend | Implemented |
| FastAPI backend | Implemented |
| Anonymous session management | Implemented |
| SQLite application database | Implemented |
| SQLAlchemy ORM | Implemented |
| LangGraph agent workflow | Implemented |
| Conversation state management | Implemented |
| Conditional agent routing | Implemented |
| Gemini integration | Implemented |
| Web search integration | Implemented |
| Academic search integration | Implemented |
| Tool execution | Implemented |
| SSE response streaming | Implemented |
| Citation delivery | Implemented |
| Usage quota enforcement | Implemented |
| IP-based rate limiting | Implemented |
| SQLite-backed LangGraph checkpointing | Implemented |
| Conversation-message indexing | Planned |
| Embedding generation for conversation memory | Planned |
| ChromaDB semantic conversation retrieval | Planned |
| Multi-agent orchestration | Future direction |

Implementation status describes the current development state. Individual components may still require further testing and refinement.

## Roadmap

### 1. Conversational Memory

- Implement automatic conversation-message indexing.
- Integrate embedding generation.
- Introduce ChromaDB-based semantic retrieval.
- Retrieve relevant historical context during agent execution.
- Improve contextual continuity across conversations.

### 2. Research Capabilities

- Improve research planning and query handling.
- Enhance search result relevance.
- Improve citation quality and source handling.
- Explore additional research tools and information sources.

### 3. Agent Architecture

- Explore specialized agent roles.
- Investigate multi-agent orchestration.
- Introduce delegation and collaborative execution where beneficial.
- Improve workflow observability and execution control.

### 4. Evaluation and Reliability

- Evaluate research response accuracy.
- Measure citation relevance.
- Test agent routing and tool selection.
- Evaluate response latency and streaming reliability.
- Improve error handling and provider-failure recovery.

## Project Philosophy

ARRA explores the engineering challenges involved in building practical AI research assistants.

The objective is not simply to connect an LLM to a chat interface, but to build a structured system capable of managing execution state, interacting with external tools, maintaining conversations and delivering research-oriented responses.

The project focuses on understanding and implementing the underlying engineering components required to move from basic LLM interactions towards more capable, stateful AI applications.

---
## Getting Started

### Prerequisites
- Python 3.11+
- Node.js and npm
- Git
- Google Gemini API key
- Tavily API key

### 1. Clone the Repository

```bash
git clone https://github.com/mohammed-hamza-ai/ARRA.git
cd ARRA
```

### 2. Backend Setup

Create a virtual environment:

```bash
python -m venv venv
```

Activate it:

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/macOS:**
```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Environment Configuration

Create the required `.env` file using the environment variables defined by the backend configuration.

Add your Gemini and Tavily API credentials.

Never commit API keys or other sensitive configuration.

### 4. Frontend Setup

Navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Configure the frontend environment variables in `.env` according to the frontend configuration.

### 5. Run the Application

Start the backend using the configured FastAPI application entry point.

Start the frontend:

```bash
npm run dev
```

Access the frontend using the URL provided by Vite.

FastAPI documentation is available at:

```text
http://localhost:8000/docs
```
