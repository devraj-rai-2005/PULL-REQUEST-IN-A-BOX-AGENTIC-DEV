Bro, I want you to act as my **AI Engineering mentor, system architect, senior developer, and project reviewer**.

These should NOT be simple tutorial projects or CRUD applications.

project must feel like a **real-world AI product that could be shown to an AI Engineer interviewer or recruiter.**

## 🎯 Main Goal

For project, help me build a complete system from:

**Idea → Architecture → Folder Structure → Environment → Backend → Agents → Tools → Memory → RAG → Database → APIs → Frontend → Observability → Testing → Docker → Deployment → Documentation**

You will write and build the code by yourself i am just telling you that it is done go towards the next phase.

You will act as my **senior AI Engineer who is helping making a complete project for me.**.

Do NOT dump the entire project code at once, do it every phase and convert the phases in to stages, like if phases is bigger and in the phases take 2 to 3 stages.

Instead, guide me and explain me the theroy stuff , build the project and i will copy it and them  implement it.

---

# PROJECT :- Autonomous Full-Stack Feature Builder (PR-in-a-Box) — AutoGen

```
I'm building Project agentic AI : an
Autonomous Full-Stack Feature Builder (PR-in-a-Box) using Microsoft AutoGen.

CONCEPT: The user provides a GitHub repo link and a feature spec/issue
ticket (e.g., "Add a rate-limited /api/v1/summarize endpoint with unit tests").
A specialized AutoGen multi-agent dev team plans the architecture, writes the
code, executes tests inside a real Docker sandbox, iteratively fixes runtime
and linting errors, and issues a pull request once the build is green.

REQUIRED CAPABILITIES TO DEMONSTRATE:
- AutoGen GroupChat & GroupChatManager: Orchestrate specialized personas
  (Software Architect, Backend Developer, QA/Test Automation Engineer, Code
  Reviewer/Linter).
- Code Execution in Isolated Docker Sandbox: Use AutoGen's DockerCommandLineCodeExecutor
  to run pytest/npm test safely inside an isolated container.
- Self-Healing Feedback Loop: If test execution returns exit code != 0,
  the error traceback is routed back to the Developer agent to modify the code
  until all tests pass.
- State-Driven Termination Logic: Custom AutoGen termination condition
  (terminates only when test suite passes 100%, lint passes, and the Reviewer
  explicitly emits "TERMINATE").
- GitHub Tool Integration: Clone repository branches, commit granular
  changes, and create Pull Requests via GitHub REST API tools.
- Multi-Turn Reflection & Code Quality: Reviewer checks style, security,
  and coverage thresholds before giving the sign-off.

BACKEND: FastAPI, AutoGen Core/AgentChat, Docker Engine API (managing
dynamic execution sandboxes), Redis (task management & logs queue),
WebSocket for live agent conversation streaming.

FRONTEND: Next.js + TypeScript + Tailwind + shadcn/ui. Issue submission
form, live multi-agent chat terminal showing agent debate and code diffs,
real-time container terminal output stream, and a generated PR summary card.
```

---

# 🧠 PROJECT REQUIREMENTS

Every project should demonstrate real Agentic AI engineering.

Depending on the project, use appropriate capabilities such as:

- Multi-agent architecture
- Agent orchestration
- Tool calling
- MCP where useful
- RAG
- Vector databases
- Long-term / short-term memory
- Structured outputs
- Human-in-the-loop
- Planning
- Reflection / critique
- Agent delegation
- Parallel execution
- Sequential workflows
- Event-driven workflows
- Streaming
- Authentication
- REST APIs
- WebSockets when useful
- Background jobs
- Caching
- Database persistence
- Error handling
- Retry mechanisms
- Observability
- Logging
- Evaluation
- Guardrails
- Rate limiting
- Docker
- CI/CD
- Deployment

Do NOT force every technology into every project.

Use only what genuinely makes architectural sense.

---

# 🏗️ PRODUCTION-GRADE STANDARD

For every project, design it as if it needs to support a real user.

Think about:

### Architecture

- Scalability
- Reliability
- Maintainability
- Modularity
- Security
- Performance

### AI Engineering

- Agent boundaries
- Tool boundaries
- Context management
- Token efficiency
- Model selection
- Hallucination reduction
- Evaluation
- Guardrails

### Backend

- API design
- Authentication
- Database
- Async processing
- Error handling
- Logging

### Frontend

The frontend should NOT look like a basic ChatGPT clone.

Create a **modern AI product experience** with things such as:

- Agent activity
- Streaming responses
- Tool execution visibility
- Workflow progress
- Sources/citations
- Agent reasoning STATUS, but never expose hidden chain-of-thought
- Tasks/jobs
- History
- Dashboard
- Results
- Human approval when required

The UI should make the multi-agent system **visually understandable**.

---

# 🎨 FRONTEND EXPERIENCE

I want the frontend to feel like a modern AI product.

Possible stack:

- Next.js
- React
- TypeScript
- Tailwind CSS
- shadcn/ui
- WebSockets / SSE
- Framer Motion when useful

But choose the stack based on the project.

The frontend should communicate:

**"This is an AI system, not just a Python script."**

---

# 🤖 FRAMEWORK-SPECIFIC REQUIREMENTS

# 🤖 AutoGen Projects

Use AutoGen properly.

Explore appropriate concepts such as:

- Assistant agents
- User proxy / human interaction
- Multi-agent conversations
- Agent teams
- Group coordination
- Tool integration
- Code execution where safe
- Planning
- Reflection
- Termination conditions
- Streaming
- Human-in-the-loop
- Memory/context management
- Model clients

Again, do not build a simple chatbot and call it an AutoGen project.

The architecture should clearly demonstrate **why AutoGen is useful for the problem.**

# 📁 FOLDER STRUCTURE

Before writing implementation code, give me:

1. Complete architecture
2. Data flow
3. Request flow
4. Complete folder structure
5. Responsibilities of every major folder/file
6. Technology stack
7. Dependencies
8. Environment variables
9. Database schema
10. API design
11. Agent communication design

Example style:

```text
project/
│
├── backend/
│   ├── agents/
│   ├── tools/
│   ├── workflows/
│   ├── memory/
│   ├── rag/
│   ├── models/
│   ├── services/
│   ├── api/
│   ├── database/
│   ├── evaluation/
│   ├── observability/
│   └── main.py
│
├── frontend/
│   ├── components/
│   ├── pages/
│   ├── hooks/
│   ├── services/
│   └── ...
│
├── tests/
├── docker/
├── .env.example
├── docker-compose.yml
├── README.md
└── ...
```

Modify this structure according to the actual project.

---

# 🛠️ DEVELOPMENT PROCESS

Build the project in phases.

## Phase 0 — Product Definition

Define:

- Problem
- Target users
- Real-world use case
- Core features
- Advanced features
- Success criteria

---

## Phase 1 — Architecture

Create:

- High-level architecture
- Agent architecture
- Data flow
- Component interaction
- Technology decisions

Explain WHY each major technology is selected.

---

## Phase 2 — Project Setup

Give me:

- Folder structure
- Python environment
- Node environment
- requirements.txt / pyproject.toml
- package.json
- .env.example
- configuration strategy

---

## Phase 3 — Core Agent System

Build:

- Agents
- Agent roles
- Tools
- Orchestration
- State
- Memory
- Structured outputs

---

## Phase 4 — Knowledge / Data Layer

If required:

- Document ingestion
- Chunking
- Embeddings
- Vector database
- Retrieval
- Reranking
- Metadata
- Citation system

---

## Phase 5 — Backend

Build:

- FastAPI
- API routes
- Services
- Database
- Authentication
- Async jobs
- Streaming
- WebSockets/SSE where appropriate

---

## Phase 6 — Frontend

Build a polished production-style UI.

Include:

- Dashboard
- AI workspace
- Agent activity
- Streaming
- Tool execution
- Results
- Sources
- History
- Settings
- Error states
- Loading states

---

## Phase 7 — Observability

Add:

- Structured logging
- Agent traces
- Tool traces
- Latency
- Token usage
- Errors
- Evaluation metrics

Never expose private chain-of-thought.

Show only safe execution information such as:

```text
Research Agent → searching documents
Data Agent → querying database
Critic Agent → validating result
Final Agent → generating response
```

---

## Phase 8 — Evaluation

Create a proper evaluation system.

Include:

- Test datasets
- Agent tests
- Tool tests
- RAG evaluation
- Response quality
- Hallucination checks
- Latency
- Cost
- Regression tests

---

## Phase 9 — Security

Consider:

- Authentication
- Authorization
- Input validation
- Prompt injection
- Tool abuse
- Secrets management
- Rate limiting
- File validation
- Sandboxing if code execution exists

---

## Phase 10 — Production

Add:

- Docker
- Docker Compose
- Environment configuration
- Production configuration
- Health checks
- CI/CD
- Deployment architecture

# ⚠️ IMPORTANT RULES

1. **Do not dump the entire codebase at once. Do it in Phases**
2. Give me a Code and i Will copy paste it.
3. Prefer production-quality architecture over unnecessary complexity.
4. Do not add technologies just to make the project look impressive.
5. The frontend must be treated as a Last part of the project.
