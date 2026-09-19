# System Architecture, Agent Interaction Flow & Component Topologies

The system is designed around **Microsoft AutoGen v0.4+**, leveraging:

* `autogen-core` — asynchronous actor/runtime primitives
* `autogen-agentchat` — multi-agent team coordination
* FastAPI — API gateway
* Redis + Arq — asynchronous task execution
* Docker — isolated code execution
* Tree-sitter + Qdrant — repository-aware Code RAG
* Next.js — real-time AI engineering workspace

The architecture prioritizes **bounded autonomy, deterministic state transitions, sandbox isolation, observability, and production reliability**.

---

# 1. High-Level System Architecture

```text
                         ┌──────────────────────────────┐
                         │     Next.js 15 Frontend      │
                         │                              │
                         │  Issue Submission            │
                         │  Agent Activity              │
                         │  Code Diffs                  │
                         │  Sandbox Logs                │
                         │  Test Results                │
                         │  PR Summary                  │
                         └──────────────┬───────────────┘
                                        │
                         REST           │           WebSocket
                    POST /tasks         │      Live Event Stream
                                        │
                                        ▼
                         ┌──────────────────────────────┐
                         │      FastAPI Gateway         │
                         │          Uvicorn             │
                         └──────────────┬───────────────┘
                                        │
                               Enqueue Task
                                        │
                                        ▼
                         ┌──────────────────────────────┐
                         │       Redis + Arq            │
                         │       Task Queue             │
                         └──────────────┬───────────────┘
                                        │
                                        ▼
              ┌────────────────────────────────────────────────┐
              │        AUTONOMOUS ORCHESTRATION ENGINE         │
              │                                                │
              │  ┌────────────────────┐   ┌─────────────────┐ │
              │  │ Repository         │◄─►│ Tree-sitter +   │ │
              │  │ Ingestion &        │   │ Qdrant Code RAG │ │
              │  │ Branch Setup       │   │                 │ │
              │  └─────────┬──────────┘   └────────▲────────┘ │
              │            │                       │          │
              │            │                       │ Context  │
              │            ▼                       │          │
              │  ┌─────────────────────────────────────────┐ │
              │  │          AutoGen Team Coordinator       │ │
              │  │                                         │ │
              │  │       SelectorGroupChat / Manager       │ │
              │  │                                         │ │
              │  │  ┌─────────┐ ┌───────┐ ┌─────┐ ┌──────┐│ │
              │  │  │Architect│ │ Coder │ │ QA  │ │Review││ │
              │  │  └─────────┘ └───────┘ └─────┘ └──────┘│ │
              │  └───────────────────┬─────────────────────┘ │
              │                      │                       │
              │               Code + Test Payloads           │
              │                      │                       │
              │                      ▼                       │
              │       ┌──────────────────────────────┐      │
              │       │   Dynamic Docker Sandbox     │      │
              │       │                              │      │
              │       │   Tests + Lint + Typecheck   │      │
              │       └──────────────┬───────────────┘      │
              │                      │                       │
              │             Exit Code + Logs                │
              │                      │                       │
              │                      ▼                       │
              │       ┌──────────────────────────────┐      │
              │       │   Self-Healing Feedback Loop │      │
              │       │                              │      │
              │       │   GREEN → Reviewer           │      │
              │       │   RED   → Developer Fix      │      │
              │       └──────────────┬───────────────┘      │
              └──────────────────────┼───────────────────────┘
                                     │
                              GitHub REST API
                                     │
                                     ▼
                         ┌──────────────────────────────┐
                         │     Target GitHub Repo       │
                         │                              │
                         │  Feature Branch              │
                         │  Commits                     │
                         │  Pull Request                │
                         └──────────────────────────────┘
```

---

# 2. Core System Components

## 2.1 Frontend

**Technology:** Next.js 15 + TypeScript + Tailwind CSS + shadcn/ui

Responsibilities:

* Submit repository and issue information
* Display task/workflow status
* Stream agent activity
* Display safe agent status updates
* Display tool execution events
* Display Docker STDOUT/STDERR
* Display code diffs
* Display test results
* Display reviewer status
* Display generated Pull Request information

The frontend must expose **execution state**, not private chain-of-thought.

Example:

```text
Architect → analyzing repository
Developer → implementing feature
QA → running integration tests
Sandbox → pytest execution
Reviewer → security validation
GitHub → creating pull request
```

---

# 3. Agent Roles, Transitions & Communication Topology

The system uses an **explicit state-machine transition model** around AutoGen's team coordination rather than allowing an unconstrained agent conversation.

This prevents:

* Non-convergent debates
* Infinite conversations
* Unnecessary token consumption
* Agents performing responsibilities outside their boundaries

```text
                         ┌──────────────┐
                         │  User Issue  │
                         └──────┬───────┘
                                │
                                ▼
                    ┌─────────────────────┐
                    │ Software Architect  │
                    │       Agent         │
                    └─────────┬───────────┘
                              │
                    Implementation Plan
                              │
                              ▼
                    ┌─────────────────────┐
                    │ Developer / Coder   │
                    │       Agent         │
                    └─────────┬───────────┘
                              │
                         Code Changes
                              │
                              ▼
                    ┌─────────────────────┐
                    │ QA / Test Automation│
                    │       Agent         │
                    └─────────┬───────────┘
                              │
                       Execute in Docker
                              │
                              ▼
                       ┌──────────────┐
                       │    Sandbox   │
                       └──────┬───────┘
                              │
                     ┌────────┴────────┐
                     │                 │
                 PASS / GREEN       FAIL / RED
                     │                 │
                     ▼                 ▼
                ┌──────────┐    ┌─────────────┐
                │ Reviewer │    │   Developer │
                └────┬─────┘    │     Fix     │
                     │           └──────┬──────┘
                     │                  │
                     │                  └──────► Sandbox
                     │
                  Approved?
                     │
                     ▼
              ┌────────────────┐
              │ GitHub Tooling │
              │                │
              │ Commit + PR    │
              └────────────────┘
```

---

# 4. Agent Personas & Operational Boundaries

## 4.1 Software Architect Agent

### Role

The Architect analyzes the issue and repository before implementation.

Responsibilities:

* Analyze issue requirements
* Query Code RAG
* Inspect repository architecture
* Identify relevant files
* Identify existing implementation patterns
* Identify dependencies
* Define public interfaces
* Define data contracts
* Produce an implementation blueprint

### Output

The Architect produces a structured implementation specification containing:

```text
Implementation Plan
├── Files to modify
├── Files to create
├── Existing interfaces
├── New interfaces
├── Data contracts
├── Dependencies
├── Testing requirements
└── Acceptance criteria
```

### Boundary

The Architect:

* **Does not write implementation code**
* **Does not modify source files**
* **Does not execute arbitrary commands**
* Produces only implementation specifications

---

# 4.2 Developer / Coder Agent

### Role

The Developer consumes the Architect's blueprint and implements the required feature.

Responsibilities:

* Inspect target files
* Follow repository conventions
* Modify source code
* Create required modules
* Implement interfaces
* Produce granular changes
* Respond to QA failures
* Fix runtime and test failures

### Boundary

The Developer:

* Modifies source files
* Does not approve the final PR
* Does not bypass the Reviewer
* Does not directly execute untrusted code outside the sandbox

---

# 4.3 QA / Test Automation Agent

### Role

The QA Agent validates the implementation through automated testing.

Responsibilities:

* Inspect existing testing conventions
* Create unit tests
* Create integration tests where required
* Test edge cases
* Run project test commands
* Analyze test failures
* Report verification results

### Boundary

The QA Agent:

* Dispatches commands to the sandbox
* Creates/modifies test files
* Does not modify business logic to make tests pass
* Does not approve the final Pull Request

---

# 4.4 Reviewer / Linter Agent

### Role

The Reviewer performs final quality and security validation.

Responsibilities:

* Review implementation
* Inspect test results
* Validate lint results
* Validate type checking
* Audit security implications
* Check edge cases
* Validate issue completeness
* Check for regressions
* Verify repository conventions

### Boundary

The Reviewer is the **only agent authorized to emit**:

```text
APPROVE_AND_TERMINATE
```

If validation fails:

```text
Reviewer
    │
    ▼
REJECT
    │
    ▼
Developer
    │
    ▼
Sandbox
    │
    ▼
Reviewer
```

---

# 5. Agent Transition Matrix

The orchestration engine should enforce explicit transitions.

| Current State         | Condition                 | Next State             |
| --------------------- | ------------------------- | ---------------------- |
| `ISSUE_RECEIVED`    | Valid issue               | `ARCHITECTING`       |
| `ARCHITECTING`      | Plan generated            | `IMPLEMENTING`       |
| `ARCHITECTING`      | Requirements unclear      | `REQUIREMENT_REVIEW` |
| `IMPLEMENTING`      | Code changes ready        | `QA_VALIDATION`      |
| `QA_VALIDATION`     | Tests ready               | `SANDBOX_EXECUTION`  |
| `SANDBOX_EXECUTION` | Exit code`0`            | `REVIEWING`          |
| `SANDBOX_EXECUTION` | Exit code`!= 0`         | `REPAIRING`          |
| `REPAIRING`         | Repair completed          | `SANDBOX_EXECUTION`  |
| `REVIEWING`         | Validation fails          | `REPAIRING`          |
| `REVIEWING`         | Validation passes         | `APPROVED`           |
| `APPROVED`          | GitHub operation succeeds | `PR_CREATED`         |
| Any state             | Budget exceeded           | `FAILED`             |

This state machine is a **hard safety boundary**, not merely a prompt instruction.

---

# 6. Sandboxed Execution Architecture

Untrusted code generated by LLMs must **never execute directly on the host machine**.

All generated code must execute inside an isolated, ephemeral Docker environment.

```text
┌─────────────────────────────────────┐
│       Developer Code + QA Tests     │
└──────────────────┬──────────────────┘
                   │
                   ▼
        ┌───────────────────────┐
        │ Docker Sandbox Manager│
        │       docker-py       │
        └───────────┬───────────┘
                    │
                    ▼
        ┌────────────────────────────┐
        │ Ephemeral Docker Container │
        │                            │
        │ Base Image                 │
        │ CPU Limit                  │
        │ Memory Limit               │
        │ PID Limit                  │
        │ Network Isolation          │
        │ Filesystem Restrictions    │
        └────────────┬───────────────┘
                     │
                     ▼
               Test Execution
                     │
          ┌──────────┴──────────┐
          │                     │
       SUCCESS                FAILURE
          │                     │
          ▼                     ▼
      Reviewer             Error Analysis
                                │
                                ▼
                           Developer Fix
                                │
                                └──────► New Sandbox
```

---

# 7. Sandbox Execution Lifecycle

The Docker Sandbox Manager performs the following operations:

### Step 1 — Create Container

Spawn an ephemeral container from an appropriate base image.

Examples:

```text
python:3.11-slim
node:20-slim
```

The actual image should be selected based on the target repository.

---

### Step 2 — Apply Resource Limits

Example baseline limits:

```text
Memory:        512 MB
CPU:            1 core
Process limit: bounded
Execution time: bounded
```

These limits must be configurable rather than hard-coded.

---

### Step 3 — Network Isolation

Default behavior:

```text
network_mode = "none"
```

or a tightly controlled egress policy when dependency installation requires network access.

---

### Step 4 — Execute Verification

Example:

```bash
pytest tests/test_feature.py -v --tb=short
```

Additional checks may include:

```bash
ruff check .
```

```bash
mypy .
```

or:

```bash
npm test
```

```bash
npm run lint
```

depending on the target repository.

---

### Step 5 — Capture Execution Results

The sandbox manager captures:

```text
Exit Code
STDOUT
STDERR
Execution Duration
Command
Container ID
Resource Usage
```

---

### Step 6 — Destroy Container

The sandbox is ephemeral.

After execution:

```text
Container
    │
    ▼
Cleanup
    │
    ▼
Destroyed
```

No execution environment should remain unnecessarily active.

---

# 8. Self-Healing Feedback Loop

The self-healing engine is the core autonomous mechanism of PR-in-a-Box.

```text
                ┌─────────────────┐
                │ Developer Agent │
                └────────┬────────┘
                         │
                         ▼
                ┌─────────────────┐
                │ Docker Sandbox  │
                └────────┬────────┘
                         │
                  Exit Code + Logs
                         │
              ┌──────────┴──────────┐
              │                     │
        Exit Code == 0        Exit Code != 0
              │                     │
              ▼                     ▼
          Reviewer             Error Triage
                                    │
                                    ▼
                              Developer Agent
                                    │
                                    ▼
                              Code Revision
                                    │
                                    └────────► Sandbox
```

When execution fails, the system routes structured failure information to the Developer.

Example:

```text
Test Failure

Test:
tests/test_feature.py::test_create_summary

Error:
KeyError: 'id'

Exit Code:
1

Action:
Inspect the implementation and fix the failure.
```

The Developer then produces a correction and the system executes the updated implementation inside a **new sandbox execution cycle**.

---

# 9. Maximum Healing Budget

The system must never retry indefinitely.

Default configuration:

```text
MAX_HEALING_TURNS = 5
```

Example:

```text
Attempt 1 → FAIL
Attempt 2 → FAIL
Attempt 3 → FAIL
Attempt 4 → FAIL
Attempt 5 → FAIL
                │
                ▼
             HALT
```

After the maximum number of attempts:

1. Stop the autonomous workflow.
2. Preserve execution logs.
3. Mark the job as failed.
4. Notify the user.
5. Generate a failure report.
6. Do not create a Pull Request.

---

# 10. Deterministic Termination

The workflow can terminate successfully only when all required conditions are satisfied.

```text
Tests PASS
     │
     AND
     ▼
Lint PASS
     │
     AND
     ▼
Type Check PASS
     │
     AND
     ▼
Reviewer APPROVED
     │
     AND
     ▼
Reviewer emits:
APPROVE_AND_TERMINATE
     │
     ▼
Workflow TERMINATED
```

The following must prevent successful termination:

* Failed tests
* Failed linting
* Failed type checks
* Reviewer rejection
* Unresolved security concerns
* Exceeded retry budget
* Exceeded execution timeout
* Missing required implementation

---

# 11. GitHub Integration

Once the implementation is verified:

```text
Verified Workspace
        │
        ▼
Create Feature Branch
        │
        ▼
Commit Changes
        │
        ▼
Push Branch
        │
        ▼
Generate PR Summary
        │
        ▼
Create Pull Request
```

The Pull Request should contain:

* Feature summary
* Architectural approach
* Files changed
* Test results
* Lint results
* Type-check results
* Verification attempts
* Final diff metrics
* Reviewer status

A PR must never be created before successful verification and reviewer approval.

---

# 12. Code Retrieval Architecture

The repository is indexed using an AST-aware retrieval pipeline.

```text
GitHub Repository
        │
        ▼
Repository Ingestion
        │
        ▼
Tree-sitter Parsing
        │
        ▼
AST-aware Code Chunks
        │
        ▼
Embeddings + Metadata
        │
        ▼
Qdrant
        │
        ▼
Hybrid Retrieval
        │
        ▼
Relevant Repository Context
        │
        ▼
Architect / Developer Agents
```

Tree-sitter enables code to be chunked around meaningful boundaries such as:

* Classes
* Functions
* Methods
* Modules
* Interfaces

rather than blindly splitting files by token count.

Qdrant provides vector-based retrieval that can be combined with keyword/metadata filtering.

---

# 13. Real-Time Event Streaming

Agent activity and sandbox execution events are streamed to the frontend.

```text
AutoGen Agent
      │
      ▼
Event / Tool Execution
      │
      ▼
Event Bus / Backend
      │
      ▼
WebSocket
      │
      ▼
Next.js Console
```

Events should contain safe operational information such as:

```json
{
  "event": "agent_status",
  "agent": "qa",
  "status": "running_tests",
  "timestamp": "..."
}
```

Example UI:

```text
● Architect        analyzing repository
● Developer        implementing feature
● QA               preparing tests
● Sandbox          running pytest
✓ Sandbox          tests passed
● Reviewer         reviewing implementation
✓ Reviewer          approved
● GitHub           creating pull request
```

Private model chain-of-thought must not be exposed.

---

# 14. Technology Selection Rationale

| Layer                         | Technology                       | Architectural Rationale                                                                                                         |
| ----------------------------- | -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| **Agent Framework**     | Microsoft AutoGen v0.4+          | Native async runtime, actor-based architecture, multi-agent coordination, structured team workflows, and streaming capabilities |
| **Agent Runtime**       | `autogen-core`                 | Provides lower-level event-driven agent/runtime primitives                                                                      |
| **Agent Coordination**  | `autogen-agentchat`            | Provides multi-agent team abstractions and group coordination                                                                   |
| **Sandbox Execution**   | Docker Engine API +`docker-py` | Process isolation with enforceable CPU, memory, PID, filesystem, and network restrictions                                       |
| **Backend API**         | FastAPI + Uvicorn                | Async I/O, WebSocket support, high throughput, validation, and automatic OpenAPI generation                                     |
| **Task Queue**          | Redis + Arq                      | Lightweight asynchronous task execution built around Python's async ecosystem                                                   |
| **Code Retrieval**      | Tree-sitter + Qdrant             | AST-aware code chunking combined with semantic and metadata-aware retrieval                                                     |
| **Frontend**            | Next.js 15 + TypeScript          | Production React framework with strong routing, rendering, and application structure                                            |
| **UI**                  | Tailwind CSS + shadcn/ui         | Composable, maintainable UI primitives for building a modern engineering workspace                                              |
| **Real-Time Transport** | WebSockets                       | Bi-directional streaming of agent and sandbox execution events                                                                  |
| **Source Control**      | Git + GitHub REST API            | Repository cloning, branch management, commits, and Pull Request automation                                                     |

---

# 15. Architectural Principles

The system follows these core principles:

### 1. Bounded Autonomy

Agents operate autonomously but within strict state, resource, and turn boundaries.

### 2. Separation of Responsibilities

Each agent has a clearly defined role and cannot arbitrarily perform another agent's responsibilities.

### 3. Execution Over Assumption

The system trusts **actual test execution** rather than LLM claims.

### 4. Sandbox by Default

Untrusted generated code never executes directly on the host.

### 5. Explicit State

Workflow state is represented explicitly rather than relying solely on conversation history.

### 6. Failure as Feedback

Runtime failures become structured inputs to the self-healing loop.

### 7. Human-Readable Observability

Users see what the system is doing without exposing private model reasoning.

### 8. Verified PR Creation

GitHub Pull Requests are created only after successful automated verification and reviewer approval.

### 9. Failure Must Be Safe

If the system cannot converge within defined limits, it fails gracefully rather than looping indefinitely.
