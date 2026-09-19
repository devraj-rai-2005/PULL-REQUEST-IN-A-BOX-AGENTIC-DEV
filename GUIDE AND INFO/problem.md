# Product Definition & System Specification

Before writing a single file, we need absolute clarity on the **business case, failure modes, user journey, and engineering boundaries**.

---

## 1. Problem Statement

Software teams lose thousands of hours handling minor feature requests, maintenance tickets, and infrastructure endpoint boilerplate — for example, adding an authenticated endpoint with rate limiting, models, and tests.

Existing single-prompt coding assistants fail on complex real-world repositories because of:

### Zero Execution Verification

LLMs can hallucinate code that:

* Fails compilation
* Violates package constraints
* Breaks existing tests
* Introduces runtime errors

### Context Blindness

Coding assistants often lack a deep understanding of:

* The target repository's architecture
* Existing coding patterns
* Dependency relationships
* Existing interfaces
* Project-specific conventions

### No Closed-Loop Iteration

Most assistants generate code once and leave the debugging and verification process to the developer.

---

# 2. Solution — PR-in-a-Box

**PR-in-a-Box** is an autonomous, event-driven, multi-agent software engineering platform that transforms a GitHub issue into a verified Pull Request.

The system:

1. Ingests a GitHub repository and natural-language issue ticket.
2. Parses the repository structure, patterns, dependencies, and existing interfaces.
3. Convenes a specialized multi-agent engineering team.
4. Generates and implements the required changes.
5. Executes the generated code and tests inside an isolated ephemeral Docker sandbox.
6. Detects failures through exit codes, tracebacks, and lint output.
7. Automatically feeds failures back to the engineering agent.
8. Iterates until the implementation passes verification.
9. Creates an isolated feature branch.
10. Commits the verified changes.
11. Opens a Pull Request containing architectural summaries, verification results, and diff metrics.

---

## 3. Multi-Agent Engineering Team

### Architect Agent

Responsible for:

* Understanding the issue requirements
* Inspecting the existing repository architecture
* Identifying relevant modules and dependencies
* Checking existing implementation patterns
* Designing the implementation approach
* Producing an implementation plan

The implementation plan should become the contract that guides the engineering phase.

---

### Engineer Agent

Responsible for:

* Implementing the feature
* Modifying existing modules where appropriate
* Creating new modules when necessary
* Following repository conventions
* Maintaining modular and idiomatic code
* Responding to QA and runtime feedback
* Fixing failures discovered during verification

---

### QA / Automation Agent

Responsible for:

* Understanding the existing test infrastructure
* Creating unit tests
* Creating integration tests where required
* Testing edge cases
* Running the project's existing test commands
* Validating expected behavior
* Reporting failures back to the engineering loop

---

### Reviewer Agent

Responsible for final validation of:

* Security
* Edge cases
* Type safety
* Code quality
* Project conventions
* Maintainability
* Test coverage
* Potential regressions

The Reviewer must explicitly approve the implementation before the system can terminate successfully.

---

# 4. Core Capabilities Matrix

| Capability                    | Production Implementation                                                                                        |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| **Agent Orchestration** | Microsoft AutoGen with GroupChat / GroupChatManager and explicit transition rules                                |
| **Sandbox Execution**   | Dynamic ephemeral Docker containers with CPU/memory limits, read-only system mounts, and restricted networking   |
| **Self-Healing Engine** | Exit-code validation → traceback/error triage → Engineer revision cycle                                        |
| **Code Retrieval**      | Tree-sitter code chunking + Qdrant hybrid vector/keyword search over repository files                            |
| **Streaming UI**        | Bi-directional WebSockets streaming agent activity, tool calls, and container STDOUT/STDERR to a Next.js console |
| **GitHub Integration**  | Repository cloning, isolated feature branches, commits, and Pull Request creation through GitHub APIs            |
| **Verification**        | Tests, linting, type checking, and reviewer approval before final PR creation                                    |
| **State Management**    | Persistent workflow/job state with explicit execution states and transition rules                                |

---

# 5. Self-Healing Execution Loop

The core differentiator of PR-in-a-Box is the **closed-loop software engineering cycle**.

```text
Issue
  │
  ▼
Architect
  │
  ▼
Engineer
  │
  ▼
QA
  │
  ▼
Docker Sandbox
  │
  ├───────────────┐
  │               │
  ▼               ▼
PASS             FAIL
  │               │
  │               ▼
  │        Error / Traceback
  │               │
  │               ▼
  │        Engineer Revision
  │               │
  │               └──────────► Sandbox
  │
  ▼
Reviewer
  │
  ├──── FAIL ────► Engineer
  │
  ▼
APPROVED
  │
  ▼
GitHub Pull Request
```

### Failure Handling

When execution returns:

```text
exit_code != 0
```

the system must:

1. Capture the execution result.
2. Capture STDOUT and STDERR.
3. Capture traceback information.
4. Identify the failing test/module.
5. Analyze the failure.
6. Route the failure back to the Engineer Agent.
7. Apply a correction.
8. Re-run verification inside a fresh sandbox.
9. Continue until success or the configured retry/turn budget is exhausted.

---

# 6. Success Criteria

## End-to-End Autonomy

From issue submission to Pull Request creation, the system should operate without manual intervention for standard feature additions.

```text
GitHub Repository
        +
Feature Specification
        │
        ▼
   Autonomous Team
        │
        ▼
Implementation
        │
        ▼
Verification
        │
        ▼
Self-Healing
        │
        ▼
Reviewer Approval
        │
        ▼
Pull Request
```

---

## Deterministic Termination

The system must prevent infinite agent loops.

Termination should require explicit conditions such as:

* Tests passing
* Linting passing
* Type checks passing where applicable
* Reviewer approval
* Successful implementation state
* No unresolved blocking issues

Additionally, strict safety limits must exist:

* Maximum agent turns
* Maximum repair iterations
* Maximum execution time
* Maximum token budget
* Maximum sandbox resource usage

The workflow must terminate safely when these limits are exceeded.

---

## Sandbox Isolation

**Untrusted LLM-generated code must never execute directly on the host server.**

All generated code execution must occur inside isolated, ephemeral Docker runtimes.

The sandbox should enforce appropriate:

* CPU limits
* Memory limits
* Execution timeouts
* Filesystem restrictions
* Network restrictions
* Process restrictions
* Container lifecycle cleanup

---

## Verified Builds

A Pull Request must **never** be created simply because the agents believe the implementation is correct.

The system must verify the implementation through actual execution.

### Minimum requirement

```text
Tests
  │
  ▼
Exit Code == 0
```

Only after successful verification should the workflow proceed toward Pull Request creation.
