# 🚀 PR-in-a-Box — Autonomous Full-Stack Multi-Agent Feature Builder

> **An autonomous AI software engineering platform that transforms a GitHub issue into a tested, reviewed, and production-ready Pull Request using a coordinated multi-agent development team.**

PR-in-a-Box is an **Agentic AI software engineering system** built with **Microsoft AutoGen v0.4**.

Instead of using a single LLM to generate code, the platform simulates an autonomous software engineering team consisting of specialized agents:

* 🧠 Software Architect
* 👨‍💻 Software Engineer
* 🧪 QA / Test Automation Engineer
* 🔍 Code Reviewer

The system can inspect an existing repository, understand the requested feature, modify the codebase, generate and execute tests inside an isolated Docker sandbox, automatically repair failures, review the implementation, and ultimately create a GitHub Pull Request.

---

# 🎯 Problem

Modern AI coding assistants can generate code quickly, but real software development requires much more than code generation.

A production feature typically requires:

```text
Understand the requirement
        ↓
Understand the existing codebase
        ↓
Design the implementation
        ↓
Write the code
        ↓
Write tests
        ↓
Execute tests
        ↓
Debug failures
        ↓
Review implementation
        ↓
Run final validation
        ↓
Commit changes
        ↓
Create Pull Request
```

Most simple AI coding projects stop after:

```text
Prompt → LLM → Code
```

PR-in-a-Box attempts to automate the complete engineering lifecycle.

---

# 💡 Solution

PR-in-a-Box treats software development as an **autonomous multi-agent workflow**.

A user provides:

1. GitHub repository
2. Repository name
3. Target branch
4. Feature/issue title
5. Technical requirements

The system then orchestrates specialized agents to complete the task.

```text
                  USER
                    │
                    ▼
          ┌──────────────────┐
          │   Feature Ticket │
          └────────┬─────────┘
                   │
                   ▼
          ┌──────────────────┐
          │     FastAPI      │
          └────────┬─────────┘
                   │
                   ▼
          ┌──────────────────┐
          │ PostgreSQL State │
          └────────┬─────────┘
                   │
                   ▼
             Redis / ARQ
                   │
                   ▼
          ┌──────────────────┐
          │  Agentic Worker  │
          └────────┬─────────┘
                   │
                   ▼
             Repository
              Ingestion
                   │
                   ▼
        Tree-sitter + Qdrant
             Code RAG
                   │
                   ▼
        ┌──────────────────────┐
        │   AutoGen Team       │
        │                      │
        │  Architect           │
        │       ↓              │
        │  Developer           │
        │       ↓              │
        │  QA Engineer         │
        │       ↓              │
        │  Code Reviewer       │
        └──────────┬───────────┘
                   │
                   ▼
          Docker Sandbox
                   │
             Tests / Lint
                   │
          ┌────────┴─────────┐
          │                  │
        FAIL                PASS
          │                  │
          ▼                  ▼
     Self-Healing         Reviewer
          │                  │
          └───────┐    ┌─────┘
                  ▼    ▼
              Final Approval
                   │
                   ▼
            GitHub Branch
                   │
                   ▼
              Commit
                   │
                   ▼
             Pull Request
```

---

# ✨ Core Features

## 🤖 Multi-Agent Software Engineering

The system uses specialized AutoGen agents instead of a single general-purpose coding agent.

### 🧠 Software Architect

Responsibilities:

* Analyze the feature request
* Inspect the repository
* Understand existing architecture
* Identify affected modules
* Design the implementation
* Define testing requirements
* Produce an implementation plan

---

### 👨‍💻 Software Engineer

Responsibilities:

* Implement the architect's plan
* Modify existing source code
* Create new modules when required
* Maintain compatibility with the existing project
* Fix failures reported by QA
* Fix issues identified during code review

---

### 🧪 QA / Test Automation Engineer

Responsibilities:

* Analyze implementation
* Create or update tests
* Execute test suites
* Run validation commands
* Inspect failures
* Provide actionable feedback
* Trigger the self-healing loop when validation fails

---

### 🔍 Code Reviewer

Responsibilities:

* Review implementation quality
* Inspect correctness
* Check maintainability
* Identify security problems
* Verify test coverage
* Validate adherence to requirements
* Approve or reject the implementation

The workflow only terminates after explicit reviewer approval.

---

# 🔄 Autonomous Self-Healing

One of the core capabilities of PR-in-a-Box is autonomous failure recovery.

Instead of stopping when tests fail:

```text
Developer
    ↓
QA
    ↓
Tests
    ↓
FAIL
    ↓
Developer
    ↓
Fix
    ↓
QA
    ↓
Tests
```

The system feeds execution results back into the development loop.

Example:

```text
pytest
   ↓
FAILED
   ↓
AssertionError
   ↓
QA analyzes failure
   ↓
Developer receives failure context
   ↓
Developer modifies implementation
   ↓
Tests execute again
```

The workflow has bounded repair attempts to prevent infinite agent loops.

---

# 🧠 Deterministic Agent Termination

The system does not allow the agents to continue indefinitely.

The workflow terminates when:

```text
Tests pass
        AND
Lint/validation passes
        AND
Code Reviewer approves
        AND
Reviewer emits:

APPROVE_AND_TERMINATE
```

A maximum message/turn limit is also applied as a safety boundary.

This provides deterministic workflow termination rather than relying entirely on LLM behavior.

---

# 🐳 Isolated Docker Code Execution

Generated code is never treated as trusted code.

The system executes repository validation inside an isolated Docker sandbox.

Sandbox restrictions include:

* Network disabled
* Memory limits
* CPU limits
* Process limits
* Dropped Linux capabilities
* `no-new-privileges`
* Workspace isolation
* Ephemeral execution containers

The sandbox is created dynamically for execution and removed after completion.

```text
Agent
  │
  ▼
Sandbox Manager
  │
  ▼
Docker Engine
  │
  ▼
Ephemeral Sandbox
  │
  ├── pytest
  ├── lint
  ├── type checking
  └── application validation
  │
  ▼
Execution Result
  │
  ├── stdout
  ├── stderr
  └── exit code
```

This allows the system to distinguish between:

```text
Code generation
```

and:

```text
Actual code execution
```

---

# 🔎 Codebase Intelligence

PR-in-a-Box does not blindly feed an entire repository to an LLM.

The codebase is processed using:

### Tree-sitter

Used for structured source-code parsing and AST-level extraction.

### Qdrant

Used as the vector database for code retrieval.

The resulting architecture enables agents to retrieve relevant portions of a repository before making implementation decisions.

```text
GitHub Repository
       │
       ▼
 Repository Ingestion
       │
       ▼
 Tree-sitter
       │
       ▼
 Code Structures / Chunks
       │
       ▼
 Embeddings
       │
       ▼
 Qdrant
       │
       ▼
 Relevant Code Retrieval
       │
       ▼
 AutoGen Agents
```

---

# 🧩 AutoGen Architecture

The project uses **Microsoft AutoGen v0.4** and its agent/team abstractions.

The main orchestration layer uses:

```text
SelectorGroupChat
```

with specialized participants.

```text
                 SelectorGroupChat
                        │
        ┌───────────────┼────────────────┐
        │               │                │
        ▼               ▼                ▼
    Architect       Developer           QA
                                        │
                                        ▼
                                    Reviewer
```

The selector is guided by an explicit software-development state machine.

---

# 🔁 Agent State Machine

The workflow follows a controlled lifecycle:

```text
ISSUE_RECEIVED
      │
      ▼
ARCHITECTING
      │
      ▼
IMPLEMENTING
      │
      ▼
QA_VALIDATION
      │
      ▼
SANDBOX_EXECUTION
      │
      ├──────── FAIL ────────┐
      │                      │
      │                      ▼
      │                 REPAIRING
      │                      │
      │                      └───────► QA_VALIDATION
      │
      ▼
REVIEWING
      │
      ├──── REJECT ──────────► REPAIRING
      │
      ▼
APPROVED
      │
      ▼
PR_CREATED
```

Terminal state:

```text
FAILED
```

is used when the workflow cannot successfully complete within its configured limits.

---

# 📡 Real-Time Execution Streaming

The frontend receives live execution events through WebSockets.

Instead of waiting for the entire workflow to finish, users can observe:

* Current workflow phase
* Agent activity
* Agent reasoning/output feed
* Tool execution
* Sandbox execution
* Test results
* Failures
* Repair attempts
* Reviewer decisions
* Pull Request creation

Example:

```text
┌─────────────────────────────────────────────┐
│ MULTI-AGENT STATE & REASONING FEED          │
├─────────────────────────────────────────────┤
│                                             │
│ 🧠 SoftwareArchitect                        │
│ Analyzing repository architecture...        │
│                                             │
│ 👨‍💻 SoftwareEngineer                        │
│ Updating src/api/routes.py                  │
│                                             │
│ 🧪 QAEngineer                               │
│ Running pytest...                           │
│                                             │
│ 🐳 Sandbox                                  │
│ pytest: 17 passed, 0 failed                 │
│                                             │
│ 🔍 CodeReviewer                             │
│ Security review completed                   │
│                                             │
│ ✅ APPROVE_AND_TERMINATE                    │
│                                             │
└─────────────────────────────────────────────┘
```

---

# 🖥️ Frontend

The frontend is built with:

* Next.js 15
* TypeScript
* React
* Tailwind CSS
* shadcn/ui
* WebSockets

The UI is designed around the concept of an AI software engineering control center rather than a traditional chatbot.

Main UI components include:

* Feature submission interface
* Repository configuration
* Agent activity feed
* Sandbox terminal
* Run status
* Diff viewer
* Pull Request summary
* Workflow phase indicator

---

# 🏗️ System Architecture

```text
┌─────────────────────────────────────────────────────┐
│                     Next.js                         │
│                    Frontend                         │
│                     :3000                           │
└────────────────────────┬────────────────────────────┘
                         │
                         │ REST / WebSocket
                         ▼
┌─────────────────────────────────────────────────────┐
│                     FastAPI                         │
│                     :8000                           │
│                                                     │
│  Runs API │ WebSocket │ Validation │ Security       │
└───────────────┬───────────────────┬─────────────────┘
                │                   │
                ▼                   ▼
        ┌──────────────┐      ┌──────────────┐
        │ PostgreSQL   │      │    Redis     │
        │   :5432      │      │    :6379     │
        └──────────────┘      └──────┬───────┘
                                     │
                                     ▼
                              ┌──────────────┐
                              │  ARQ Worker  │
                              └──────┬───────┘
                                     │
                       ┌─────────────┼─────────────┐
                       │             │             │
                       ▼             ▼             ▼
                  AutoGen       Qdrant       Docker SDK
                   Team          :6333            │
                       │                           │
                       │                           ▼
                       │                  Ephemeral Sandbox
                       │
                       ▼
                 Gemini Model
                       │
                       ▼
                GitHub Integration
```

---

# 🛠️ Technology Stack

## Backend

| Technology             | Purpose                      |
| ---------------------- | ---------------------------- |
| Python 3.10            | Core language                |
| FastAPI                | REST API                     |
| Uvicorn                | ASGI server                  |
| Microsoft AutoGen v0.4 | Multi-agent orchestration    |
| Gemini                 | LLM provider                 |
| SQLAlchemy             | Database ORM                 |
| PostgreSQL             | Persistent application state |
| Redis                  | Queue/event infrastructure   |
| ARQ                    | Background job processing    |
| Docker SDK             | Sandbox management           |
| GitPython              | Repository operations        |
| Tree-sitter            | Source-code parsing          |
| Qdrant                 | Vector retrieval             |
| Structlog              | Structured logging           |
| Pydantic               | Configuration and validation |

## Frontend

| Technology   | Purpose                     |
| ------------ | --------------------------- |
| Next.js 15   | Web application             |
| React        | UI                          |
| TypeScript   | Type-safe frontend          |
| Tailwind CSS | Styling                     |
| shadcn/ui    | UI components               |
| WebSocket    | Real-time execution updates |

## Infrastructure

| Technology     | Purpose                            |
| -------------- | ---------------------------------- |
| Docker         | Containerization                   |
| Docker Compose | Local infrastructure orchestration |
| PostgreSQL     | Persistent state                   |
| Redis          | Background jobs                    |
| Qdrant         | Vector database                    |
| Docker Sandbox | Generated-code execution           |

---

# 📁 Project Structure

```text
pr-in-a-box/
│
├── .env.example
├── .gitignore
├── README.md
├── pyproject.toml
├── docker-compose.yml
│
├── docker/
│   ├── app.Dockerfile
│   └── sandbox.Dockerfile
│
├── frontend/
│   ├── Dockerfile
│   ├── package.json
│   ├── public/
│   └── src/
│       ├── app/
│       ├── components/
│       ├── hooks/
│       ├── lib/
│       └── types/
│
├── backend/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── agents/
│   │   ├── client.py
│   │   ├── team.py
│   │   ├── termination.py
│   │   └── personas/
│   │       ├── architect.py
│   │       ├── developer.py
│   │       ├── qa.py
│   │       └── reviewer.py
│   │
│   ├── api/
│   │   ├── router.py
│   │   └── endpoints/
│   │       ├── runs.py
│   │       └── ws.py
│   │
│   ├── config/
│   │   └── settings.py
│   │
│   ├── core/
│   │   ├── logging.py
│   │   └── events.py
│   │
│   ├── database/
│   │   ├── session.py
│   │   └── models.py
│   │
│   ├── rag/
│   │   ├── parser.py
│   │   └── retriever.py
│   │
│   ├── sandbox/
│   │   ├── manager.py
│   │   └── executor.py
│   │
│   ├── security/
│   │   ├── path_jail.py
│   │   ├── rate_limiter.py
│   │   └── command_guardrail.py
│   │
│   ├── tools/
│   │   ├── filesystem.py
│   │   ├── git_ops.py
│   │   └── github_client.py
│   │
│   └── workers/
│       └── task_worker.py
│
└── tests/
    ├── conftest.py
    ├── test_agents.py
    ├── test_config.py
    ├── test_evaluation.py
    ├── test_observability.py
    ├── test_rag.py
    ├── test_sandbox.py
    ├── test_security.py
    └── test_team_orchestration.py
```

---

# 🚀 Getting Started

## Prerequisites

Install the following:

* Python 3.10
* Docker Desktop
* Git
* Node.js / npm
* GitHub account
* Gemini API access

Verify:

```bash
python --version
docker --version
docker compose version
git --version
node --version
npm --version
```

The project targets:

```text
Python 3.10.x
```

---

# 🔐 Environment Variables

Create a `.env` file from the provided example.

### Linux / macOS

```bash
cp .env.example .env
```

### Windows PowerShell

```powershell
Copy-Item .env.example .env
```

Configure the required secrets:

```env
GEMINI_API_KEY=your_gemini_api_key
GITHUB_TOKEN=your_github_token

GEMINI_MODEL=gemini-3.1-flash-lite-preview
GEMINI_EMBEDDING_MODEL=gemini-embedding-001

DATABASE_URL=postgresql+asyncpg://postgres:postgrespassword@postgres:5432/prinabox

REDIS_URL=redis://redis:6379/0

QDRANT_HOST=qdrant
QDRANT_PORT=6333

SANDBOX_WORKSPACE_ROOT=/tmp/prinabox/workspaces

DOCKER_SANDBOX_IMAGE=prinabox-sandbox:latest

ENVIRONMENT=production
LOG_LEVEL=INFO
```

> ⚠️ **Never commit `.env` to Git.**

---

# 🐳 Running with Docker

The application is designed to run as a multi-service Docker environment.

The main services are:

```text
API
Worker
Frontend
PostgreSQL
Redis
Qdrant
```

The Docker sandbox is created dynamically for code execution.

---

## 1. Build the Sandbox Image

The sandbox image is used by the agent worker to execute generated code.

```bash
docker build -t prinabox-sandbox:latest -f docker/sandbox.Dockerfile .
```

Verify:

```bash
docker images prinabox-sandbox
```

You should see:

```text
prinabox-sandbox   latest
```

---

## 2. Start the Application Stack

If the required images already exist:

```bash
docker compose up -d
```

To build and start:

```bash
docker compose up --build -d
```

---

## 3. Check Services

```bash
docker compose ps
```

Expected services:

```text
prinabox-api
prinabox-worker
prinabox-frontend
prinabox-postgres
prinabox-redis
prinabox-qdrant
```

---

# 🌐 Application URLs

### Frontend

```text
http://localhost:3000
```

### Backend

```text
http://localhost:8000
```

### FastAPI Documentation

```text
http://localhost:8000/docs
```

### Qdrant

```text
http://localhost:6333
```

---

# 🧪 Running Tests

Create/activate your Python environment:

```bash
conda activate autogen
```

Run the complete test suite:

```bash
pytest -v
```

Run a specific test module:

```bash
pytest tests/test_agents.py -v
```

Sandbox tests:

```bash
pytest tests/test_sandbox.py -v
```

Security tests:

```bash
pytest tests/test_security.py -v
```

RAG tests:

```bash
pytest tests/test_rag.py -v
```

---

# 🔬 Testing Strategy

PR-in-a-Box contains multiple layers of validation.

## Unit Tests

Validate isolated components such as:

* Configuration
* Agent termination
* Security utilities
* Evaluation logic
* RAG parsing
* Metrics

## Integration Tests

Validate:

* Agent team construction
* Sandbox execution
* Database interactions
* Background worker behavior
* API behavior

## Security Tests

Validate:

* Path traversal protection
* Workspace boundaries
* Command guardrails
* Rate limiting
* Sandbox restrictions

## Evaluation Tests

Validate:

* Code evaluation
* Self-healing behavior
* Healing efficiency
* Benchmark integrity

---

# 🔒 Security Architecture

Security is a first-class part of the system because the platform executes AI-generated code.

## Workspace Path Jail

Generated code is restricted to its assigned workspace.

Attempts such as:

```text
../../secret.txt
```

are rejected.

---

## Command Guardrails

Potentially dangerous commands are intercepted before execution.

The system distinguishes between legitimate development commands and dangerous operations.

---

## Docker Isolation

Sandbox containers use restrictions such as:

```text
network_mode = none
memory limits
CPU limits
PID limits
cap_drop = ALL
no-new-privileges
```

This significantly reduces the attack surface of generated code.

---

## Resource Limits

Sandbox execution is bounded using:

* CPU quotas
* Memory limits
* PID limits
* Execution timeouts

This prevents runaway processes from consuming unlimited resources.

---

## Rate Limiting

API endpoints are protected with rate limiting to reduce abuse and accidental request flooding.

---

# 🔄 Complete Execution Flow

A complete run looks like this.

## Step 1 — Submit Feature

User submits:

```text
Repository:
https://github.com/example/project

Feature:
Add rate-limited /api/v1/summarize endpoint

Requirements:
- Add endpoint
- Implement rate limiting
- Add tests
- Maintain existing API behavior
```

---

## Step 2 — Create Run

FastAPI creates a persistent feature-run record.

Example lifecycle:

```text
QUEUED
```

---

## Step 3 — Queue Background Job

The API sends the task to Redis/ARQ.

```text
FastAPI
   ↓
Redis
   ↓
ARQ Worker
```

This prevents long-running agent workflows from blocking the HTTP request.

---

## Step 4 — Clone Repository

The worker prepares an isolated workspace and clones the target repository.

```text
GitHub
   ↓
Workspace
```

---

## Step 5 — Index Codebase

The repository is parsed using Tree-sitter and indexed for retrieval.

```text
Repository
    ↓
Tree-sitter
    ↓
Code chunks
    ↓
Embeddings
    ↓
Qdrant
```

---

## Step 6 — Architect Agent

The Architect examines the issue and repository structure.

Output:

```text
Implementation Plan
```

---

## Step 7 — Developer Agent

The Developer implements the plan.

```text
Existing Code
     +
Implementation Plan
     ↓
Modified Repository
```

---

## Step 8 — QA Agent

The QA agent creates or updates tests and executes them.

Example:

```text
pytest
```

---

## Step 9 — Sandbox Execution

Tests execute inside an isolated Docker container.

The system captures:

```text
Exit Code
stdout
stderr
execution duration
```

---

## Step 10 — Self-Healing

If validation fails:

```text
FAIL
 ↓
QA Analysis
 ↓
Developer Repair
 ↓
Sandbox
 ↓
Tests
```

The loop continues until:

```text
PASS
```

or the configured repair limit is reached.

---

## Step 11 — Code Review

The Reviewer checks:

* Correctness
* Security
* Maintainability
* Requirements
* Testing
* Code quality

---

## Step 12 — Approval

The workflow terminates only after the Reviewer explicitly emits:

```text
APPROVE_AND_TERMINATE
```

---

## Step 13 — GitHub Integration

The system creates:

```text
Feature Branch
     ↓
Commit
     ↓
Pull Request
```

---

# 📊 Run State Model

Feature runs use explicit states:

```text
QUEUED
CLONING
INDEXING
PLANNING
IMPLEMENTING
QA_VALIDATION
SANDBOX_EXECUTION
REPAIRING
REVIEWING
APPROVED
PR_CREATED
FAILED
```

This allows the frontend and backend to track the workflow deterministically.

---

# 📡 API Overview

The backend exposes APIs for feature execution and run monitoring.

### Create Run

```http
POST /api/v1/runs
```

Creates a new autonomous engineering run.

### Run Status

```http
GET /api/v1/runs/{run_id}
```

### Real-Time Execution

```text
WebSocket /api/v1/ws/runs/{run_id}
```

### Health

```http
GET /healthz
```

### Interactive API Documentation

```text
http://localhost:8000/docs
```

---

# 🧠 Why Multi-Agent Instead of One Agent?

A single agent has to simultaneously reason about:

```text
Architecture
Coding
Testing
Debugging
Security
Review
```

PR-in-a-Box separates these responsibilities.

```text
                 Software Task
                       │
                       ▼
                 ┌───────────┐
                 │ Architect │
                 └─────┬─────┘
                       │
                       ▼
                 ┌───────────┐
                 │ Developer │
                 └─────┬─────┘
                       │
                       ▼
                     QA
                       │
              ┌────────┴────────┐
              │                 │
             FAIL              PASS
              │                 │
              ▼                 ▼
          Developer          Reviewer
              │                 │
              └───────┐   ┌─────┘
                      ▼   ▼
                    Done
```

This separation provides:

* Specialized reasoning
* Independent validation
* Automated feedback loops
* Better software-engineering structure
* Explicit quality gates
* More controllable agent behavior

---

# 🏆 Production-Oriented Design Principles

PR-in-a-Box is designed around several principles.

### 1. Agents Are Not Trusted

LLM-generated output must be validated through execution and review.

### 2. Execution Is Isolated

Generated code runs inside a restricted sandbox.

### 3. Workflow State Is Persistent

Long-running tasks are stored in PostgreSQL.

### 4. Background Work Is Asynchronous

ARQ + Redis handle long-running engineering tasks.

### 5. Agent Execution Is Observable

WebSocket events expose workflow activity to the frontend.

### 6. Termination Is Deterministic

Explicit approval and bounded message counts prevent infinite loops.

### 7. Failures Become Feedback

Test failures are fed back into the development loop.

### 8. GitHub Is the Final Integration Point

The goal is not merely to generate code but to produce a usable Pull Request.

---

# ⚙️ Local Development

## Backend

Create the environment:

```bash
conda create -n autogen python=3.10
conda activate autogen
```

Install the project:

```bash
pip install -e .
```

Run the API:

```bash
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## Worker

Start Redis first.

Then:

```bash
arq backend.workers.task_worker.WorkerSettings
```

The worker will process queued feature runs.

---

## Frontend

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://localhost:3000
```

If port `3000` is already occupied by the Docker frontend, Next.js may automatically select another port such as `3001`.

---

# 🐳 Docker Development

Recommended workflow:

```bash
docker build -t prinabox-sandbox:latest -f docker/sandbox.Dockerfile .

docker compose up --build -d

docker compose ps
```

View API logs:

```bash
docker compose logs api -f
```

Worker logs:

```bash
docker compose logs worker -f
```

Frontend logs:

```bash
docker compose logs frontend -f
```

Stop everything:

```bash
docker compose down
```

Stop and remove volumes:

```bash
docker compose down -v
```

> ⚠️ Removing volumes deletes local PostgreSQL, Redis, and Qdrant persistent data.

---

# 📈 Observability

The system uses structured logging to track:

* Feature run lifecycle
* Agent execution
* Database operations
* Sandbox creation
* Sandbox teardown
* Test execution
* Errors
* Repair attempts
* Workflow state changes

Example:

```text
Run started
    ↓
Repository cloned
    ↓
Repository indexed
    ↓
Agent planning
    ↓
Implementation
    ↓
Sandbox execution
    ↓
Test failure
    ↓
Repair attempt #1
    ↓
Sandbox execution
    ↓
Tests passed
    ↓
Code review
    ↓
Approved
    ↓
PR created
```

---

# 🧪 Example Feature Ticket

Example input:

```text
Repository:
https://github.com/example/example-api

Feature:
Add a rate-limited /api/v1/summarize endpoint

Requirements:

1. Create POST /api/v1/summarize.
2. Accept text input.
3. Return a generated summary.
4. Apply API rate limiting.
5. Add pytest coverage.
6. Preserve existing endpoints.
7. Ensure lint and tests pass.
```

Expected autonomous workflow:

```text
Architect
   ↓
Implementation plan
   ↓
Developer
   ↓
Source changes
   ↓
QA
   ↓
Tests
   ↓
Docker Sandbox
   ↓
Pass / Repair
   ↓
Reviewer
   ↓
Approval
   ↓
GitHub Pull Request
```

---

# 🎯 Definition of Done

A feature run is considered successfully completed only when:

```text
☑ Repository successfully cloned
☑ Feature requirements understood
☑ Architecture planned
☑ Implementation completed
☑ Tests created/updated
☑ Tests executed in isolated sandbox
☑ Failures automatically repaired when possible
☑ Validation passes
☑ Code review passes
☑ Reviewer explicitly approves
☑ Feature branch created
☑ Changes committed
☑ GitHub Pull Request created
☑ Final run state persisted
☑ Execution events streamed to frontend
```

Simply generating files is **not considered completion**.

---

# 🛡️ Failure Handling

The platform handles failures at multiple levels.

## LLM Failure

Transient model/API failures should be handled through retry and bounded recovery mechanisms.

## Code Failure

```text
Test failure
    ↓
QA feedback
    ↓
Developer repair
```

## Sandbox Timeout

```text
Timeout
    ↓
Terminate sandbox
    ↓
Return failure information
    ↓
Repair / retry
```

## Review Rejection

```text
Reviewer rejection
    ↓
Developer
    ↓
Fix findings
    ↓
QA
    ↓
Reviewer
```

## Maximum Repair Limit

If the system cannot recover within the configured repair budget:

```text
FAILED
```

The failure is persisted for inspection.

---

# 🔐 Security Considerations

Because PR-in-a-Box executes AI-generated source code, deployment security is critical.

For local development, Docker isolation is used to reduce risk.

For production deployment, additional hardening should include:

* Dedicated sandbox worker infrastructure
* Strong container isolation
* Read-only host filesystems where possible
* Strict CPU/memory quotas
* Network policies
* Secret isolation
* Container image scanning
* Authentication and authorization
* Audit logging
* GitHub token scope minimization
* Per-run workspace isolation
* Job concurrency limits
* Persistent security monitoring

> ⚠️ The Docker socket boundary should be carefully isolated in production because Docker Engine access is highly privileged.

---

# 🚧 Current Development Status

The project has implemented and validated major infrastructure components including:

```text
✅ FastAPI backend
✅ PostgreSQL persistence
✅ Redis / ARQ worker
✅ AutoGen multi-agent team
✅ Gemini model client
✅ Agent termination condition
✅ Docker sandbox execution
✅ Sandbox timeout handling
✅ Self-healing evaluation
✅ Tree-sitter parsing
✅ Qdrant integration
✅ Security guardrails
✅ Rate limiting infrastructure
✅ Structured logging
✅ WebSocket run streaming
✅ Next.js frontend
✅ Docker Compose infrastructure
```

The project is being validated through automated tests and real end-to-end execution rather than treating successful code generation as completion.

---

# 🗺️ Roadmap

## Phase 1 — Foundation

* Project architecture
* Backend setup
* Frontend setup
* Docker infrastructure
* PostgreSQL
* Redis
* Qdrant

## Phase 2 — Agentic Engineering Team

* Architect agent
* Developer agent
* QA agent
* Reviewer agent
* AutoGen orchestration
* Deterministic termination

## Phase 3 — Repository Intelligence

* Repository ingestion
* Tree-sitter parsing
* Code chunking
* Vector retrieval
* Qdrant integration

## Phase 4 — Execution & Self-Healing

* Docker sandbox
* Test execution
* Timeout handling
* Failure feedback
* Repair loop
* Evaluation metrics

## Phase 5 — GitHub Automation

* Production-grade branch management
* Automated commits
* Pull Request creation
* PR metadata
* Final validation gate

## Phase 6 — Production Hardening

* Authentication
* Authorization
* Secret management
* Distributed execution
* Advanced sandbox isolation
* Monitoring
* CI/CD
* Production deployment

---

# 🧠 Engineering Challenges Solved

This project demonstrates practical solutions to several difficult Agentic AI engineering problems.

### Multi-Agent Coordination

**Problem:** How do multiple specialized agents collaborate without producing chaotic conversations?

**Solution:** Explicit state-driven `SelectorGroupChat` orchestration.

### Autonomous Debugging

**Problem:** How does an agent recover from generated code failing tests?

**Solution:** Sandbox execution → failure feedback → developer repair → re-validation.

### Safe Code Execution

**Problem:** How can AI-generated code be executed without trusting it?

**Solution:** Isolated Docker execution with resource and capability restrictions.

### Repository Understanding

**Problem:** How can agents reason about large existing codebases?

**Solution:** Tree-sitter parsing + vector retrieval through Qdrant.

### Long-Running Workflows

**Problem:** How can agent execution happen without blocking HTTP requests?

**Solution:** FastAPI + Redis + ARQ background workers.

### Real-Time Visibility

**Problem:** How can users see what the autonomous system is doing?

**Solution:** WebSocket-based execution event streaming.

### Deterministic Completion

**Problem:** How can an autonomous agent know when it is actually finished?

**Solution:** Tests + validation + explicit reviewer approval + bounded termination.

---

# 📚 What This Project Demonstrates

This project is designed to demonstrate practical experience with:

* Agentic AI
* Multi-agent systems
* Microsoft AutoGen
* LLM orchestration
* Software engineering agents
* Autonomous coding
* Self-healing agents
* RAG
* Code intelligence
* Tree-sitter
* Vector databases
* Qdrant
* FastAPI
* PostgreSQL
* Redis
* ARQ
* Docker
* Secure code execution
* GitHub automation
* WebSockets
* Next.js
* TypeScript
* Async Python
* Distributed/background processing
* Observability
* API security
* Test automation

---

# 🏅 Why PR-in-a-Box?

The objective is not to build another:

```text
Chatbot
```

or:

```text
Prompt → Generate Code
```

The objective is to build an **autonomous software engineering workflow**.

The system attempts to move from:

```text
Human Requirement
       ↓
AI Planning
       ↓
AI Implementation
       ↓
Automated Testing
       ↓
Real Code Execution
       ↓
Autonomous Repair
       ↓
Independent Review
       ↓
GitHub Pull Request
```

This makes PR-in-a-Box an example of applying Agentic AI to a realistic software engineering workflow.

---

# 👨‍💻 Author

**Devraj Rai**

AI Engineer / Machine Learning Engineer

Focused on:

```text
Artificial Intelligence
Machine Learning
Agentic AI
LLM Systems
Multi-Agent Architecture
AI Automation
Production AI Engineering
```

---

# ⭐ If You Like This Project

If you find this project useful or interesting:

* ⭐ Star the repository
* 🍴 Fork the project
* 🐛 Open an issue
* 💡 Suggest improvements
* 🔧 Submit a Pull Request

---

# 📄 License

This project is intended for educational, research, and portfolio purposes.

Add your preferred license here before publishing the repository.

---

# ⚠️ Disclaimer

PR-in-a-Box executes AI-generated code and interacts with external repositories.

Do not run untrusted repositories or generated workloads against sensitive infrastructure without implementing appropriate production security controls.

For production deployments, use dedicated execution infrastructure, strict isolation, least-privilege credentials, network policies, authentication, monitoring, and secret management.
