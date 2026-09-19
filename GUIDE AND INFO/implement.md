# FOR MAKING A DOCKER SANDBOX IMAGE

```
docker build -t prinabox-sandbox:latest -f docker/sandbox.Dockerfile .
```

# CREATE A DOCKER IMAGE

```
docker compose up --build -d
```

# TEST THIS THING

```
pytest tests/test_config.py -v
```

# FOR CHECKING THE DOCKER SANDBOX

```
pytest tests/test_sandbox.py -v
```

# CHECKING THE AGENTS

```
pytest tests/test_agents.py -v
```

# FOR CHECKING ORCHESTRATOR

```
pytest tests/test_team_orchestration.py -v
```

# FOR CHECKING THE RAG

```
pytest tests/test_rag.py -v
```

# CHECKING THE OBSERVALITY

```
pytest tests/test_observability.py -v
```

# CHECKING THE SECURITY

```
pytest tests/test_security.py -v
```

# CHECKING THE COMPLETE TEST

```
pytest -v
```

# BACKEND CHECK

```
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

# THEN TEST THE BACKEND IN OTHER TERMINAL WHILE RUNNING THE FASTAPI

```
arq backend.workers.task_worker.WorkerSettings
```

# DOWNLOAD FRONTEND

```
cd frontend
npm install
```

# CHECKING THE FRONTEND

```
cd frontend
npm run dev
```

# ACTIVATE ALL THE DOCKER IMAGES

```
docker compose up -d
```

# CHECKING THE SYSTEM

### ENSURE THAT DOCKER IS RUNNING IN THE BACKEND

## TERMINAL 1 :- BACKEND

```
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

# TERMINAL 2nd :- FRONTEND

```
npm run dev
```

# TERMINAL 3rd :-  WORKER



```
arq backend.workers.task_worker.WorkerSettings
```

# TESTING THE SYSTEM

## EXAMPLE 1

### Target Repository URL:

```
https://github.com/devraj-rai-2005/test-target-repo
```

```
https://github.com/devraj-rai-2005/test-project-autogen
```

### Repo Name (owner/name):

```
devraj-rai-2005/test-target-repo
```

```
devraj-rai-2005/test-project-autogen
```

### Feature Ticket Title:

```
Add math helper functions with pytest test suite
```

### Technical Issue Requirements:

```
Create a module src/math_utils.py containing two functions:

1. add(a: int, b: int) -> int
2. multiply(a: int, b: int) -> int

Write unit tests in tests/test_math_utils.py using pytest that verify both functions with positive, negative, and zero inputs.
Pre-Flight Verification Checklist
```

## EXAMPLE 2 :-

### Ticket Title

```
feat: Add string manipulation utilities with pytest suite
```

### Technical Issue Requirements

```
Create a new module src/string_utils.py containing:
1. reverse_string(s: str) -> str
2. is_palindrome(s: str) -> bool (case-insensitive, ignore spaces)
3. truncate(s: str, max_len: int) -> str (appends '...' if truncated)

Add pytest tests in tests/test_string_utils.py covering typical strings, empty strings, and special characters.
Ensure all tests run inside the sandbox and pass.
```

## EXAMPLE 3 :-

### Ticket Title

```
fix: Correct discount calculation in checkout pricing engine
```

### Technical Issue Requirements

```
The calculate_total() function in src/pricing.py currently applies a 10% tax before applying promotional discounts, leading to an overcharge bug.

1. Adjust calculate_total(cart, discount_pct) so promotional discounts apply before tax.
2. Ensure price cannot drop below 0.
3. Add regression tests in tests/test_pricing.py to ensure discount ordering is preserved.
```

## EXAMPLE 4 :-

### Ticket Title

```
feat: Add health check and system metrics FastAPI route
```

### Technical Issue Requirements

```
Add an endpoint GET /api/v1/health/system in src/api/routes/health.py.

Response JSON schema:
- status: 'healthy'
- uptime_seconds: float
- database_connected: bool
- redis_connected: bool

Write integration tests using httpx.AsyncClient in tests/test_health.py verifying 200 OK and valid JSON response keys.
```
