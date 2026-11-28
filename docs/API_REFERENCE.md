# N.O.I.R. REST API Reference Specification
**Version 1.0.0 — OpenAPI 3.1 Compliant**
*First-Party Sovereign Gateway Interface*

---

## 1. Authentication & Security

All private endpoints require Bearer token authentication in the HTTP header:
```http
Authorization: Bearer noir_sk_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
```
Keys are generated using the `noir auth create-key` CLI command or via the `/api/v1/auth/keys` endpoint. Requests without valid keys or lacking required scopes return `401 Unauthorized` or `403 Forbidden`.

---

## 2. Gateway Health & System Diagnostics

### `GET /api/v1/health`
Public liveness probe returning system status and hardware resource headroom.
- **Authentication**: None (Public)
- **Response `200 OK`**:
```json
{
  "status": "healthy",
  "system": "N.O.I.R.",
  "version": "0.1.0",
  "ram": {
    "total_gb": 7.3,
    "available_gb": 1.49,
    "used_percent": 79.5
  },
  "metrics": {
    "status": "healthy",
    "cpu_percent": 1.8,
    "ram": {
      "total_gb": 7.3,
      "available_gb": 1.49,
      "used_percent": 79.5
    },
    "disk_c": {
      "total_gb": 476.1,
      "free_gb": 14.2,
      "used_gb": 461.9
    },
    "zero_paid_api_policy_enforced": true,
    "first_party_api_owned": true
  }
}
```

### `GET /api/v1/system/info`
Detailed diagnostic telemetry for authenticated administrators.
- **Authentication**: Required (`admin` scope)
- **Response `200 OK`**:
```json
{
  "system": "N.O.I.R.",
  "version": "0.1.0",
  "authenticated_as": "usr_owner_001",
  "telemetry": { ... }
}
```

---

## 3. Cryptographic Key Management

### `POST /api/v1/auth/keys`
Create a new scoped API key.
- **Authentication**: Required (`admin` scope)
- **Request Body**:
```json
{
  "name": "Desktop Client Key",
  "scopes": ["chat", "memory:read", "memory:write", "secretary:manage"]
}
```
- **Response `200 OK`**:
```json
{
  "key_id": "key_9b2d8f1e",
  "api_key": "noir_sk_9b2d8f1e4c7a2b0e...",
  "name": "Desktop Client Key",
  "scopes": ["chat", "memory:read", "memory:write", "secretary:manage"],
  "created_at": "2026-11-28 18:00:00"
}
```

### `GET /api/v1/auth/keys`
List active API keys (hashes obscured).
- **Authentication**: Required (`admin` scope)

### `DELETE /api/v1/auth/keys/{key_prefix}`
Revoke an API key by its prefix.
- **Authentication**: Required (`admin` scope)

---

## 4. Cognitive Chat & Model Inference

### `POST /api/v1/chat`
Execute conversational inference through the Cognitive Hybrid Router with automated memory grounding.
- **Authentication**: Required (`chat` or `admin` scope)
- **Request Body**:
```json
{
  "prompt": "Summarize my syllabus preparation plan",
  "message": "Summarize my syllabus preparation plan",
  "stream": false,
  "agent_id": "orchestrator",
  "force_tier": null,
  "consensus": false,
  "consent_external": false,
  "enable_memory": true
}
```
- **Response `200 OK` (JSON Mode)**:
```json
{
  "agent": "orchestrator",
  "response": "Based on your indexed facts, you are preparing for HSC Physics and Higher Mathematics...",
  "model": "qwen2.5:1.5b",
  "model_used": "qwen2.5:1.5b",
  "finish_reason": "stop",
  "memory_grounded": true,
  "zero_paid_api": true
}
```
- **Response `200 OK` (Streaming Mode, `stream=true`)**: Server-Sent Events (`text/event-stream`):
```text
data: {"event": "start", "agent": "orchestrator"}

data: {"event": "token", "chunk": "Based on "}

data: {"event": "done", "model": "qwen2.5:1.5b"}
```

### `GET /api/v1/models`
Inspect local and available models.
- **Authentication**: Required (`chat` scope)

---

## 5. Persistent Unified Memory Store

### `POST /api/v1/memory/facts`
Store and vector-index a semantic fact.
- **Authentication**: Required (`memory:write` or `admin` scope)
- **Request Body**:
```json
{
  "content": "Candidate preparing for HSC Physics and Higher Mathematics",
  "category": "study"
}
```
- **Response `200 OK`**:
```json
{
  "fact_id": "fact_7a2e8c1b",
  "content": "Candidate preparing for HSC Physics and Higher Mathematics",
  "category": "study",
  "dimensions": 384,
  "created_at": "2026-11-28 18:05:00"
}
```

### `GET /api/v1/memory/facts`
Query indexed facts by category or search term.
- **Authentication**: Required (`memory:read` or `admin` scope)
- **Query Parameters**: `category` (optional), `limit` (default: 50)

### `DELETE /api/v1/memory/facts/{fact_id}`
Delete a fact from persistent storage.
- **Authentication**: Required (`memory:write` or `admin` scope)

---

## 6. Master-of-Experts Task Swarm

### `GET /api/v1/agents`
List registered expert agents.
- **Authentication**: Required (`swarm:manage` or `admin` scope)
- **Response `200 OK`**:
```json
{
  "count": 6,
  "agents": [
    {"agent_id": "orchestrator", "role": "Master Orchestrator", "description": "High-level goal coordinator"},
    {"agent_id": "planner", "role": "Swarm Planner", "description": "DAG task decomposer"},
    {"agent_id": "researcher", "role": "Context Researcher", "description": "Information harvester"},
    {"agent_id": "coder", "role": "Code Engineer", "description": "Algorithmic implementation"},
    {"agent_id": "architect", "role": "System Architect", "description": "Interface and schema designer"},
    {"agent_id": "qa", "role": "Quality Assurance", "description": "Automated verification"}
  ]
}
```

### `POST /api/v1/swarm/jobs`
Submit an objective or an explicit DAG schema for asynchronous background execution.
- **Authentication**: Required (`swarm:manage` or `admin` scope)
- **Request Body (Objective Mode)**:
```json
{
  "objective": "Prepare Physics Mechanics and Calculus Practice Set"
}
```
- **Request Body (Explicit DAG Mode)**:
```json
{
  "title": "Custom Pipeline",
  "nodes": [
    {"node_id": "n1", "agent_id": "researcher", "action": "gather_notes"},
    {"node_id": "n2", "agent_id": "coder", "action": "solve_equations", "depends_on": ["n1"]}
  ]
}
```
- **Response `200 OK`**:
```json
{
  "message": "Swarm job submitted and queued for execution.",
  "job_id": "job_4596cf1b8d6f",
  "title": "Prepare Physics Mechanics and Calculus Practice Set",
  "total_nodes": 4,
  "nodes": { ... }
}
```

### `GET /api/v1/swarm/jobs/{job_id}`
Inspect job status, progress percentage, and individual task node states.

### `POST /api/v1/swarm/jobs/{job_id}/pause`
Pause execution of an active swarm job.

### `POST /api/v1/swarm/jobs/{job_id}/resume`
Resume a paused swarm job.

---

## 7. Personal Secretary & Daily Agenda

### `POST /api/v1/secretary/routines`
Create a scheduled routine.
- **Request Body**:
```json
{
  "title": "Morning Physics Problem Solving",
  "time_of_day": "06:30",
  "recurrence": "daily"
}
```

### `POST /api/v1/secretary/reminders`
Create a deadline reminder.
- **Request Body**:
```json
{
  "message": "Submit Chemistry Lab Assignment",
  "due_at": "2026-11-29 18:00",
  "priority": "high"
}
```

### `GET /api/v1/secretary/agenda`
Retrieve current daily briefing, routines, and pending reminders.
- **Response `200 OK`**:
```json
{
  "briefing": "Good day. You have 1 scheduled daily routines and 1 pending deadlines/reminders on your active agenda.",
  "routines": [ ... ],
  "reminders": [ ... ]
}
```

---

## 8. HSC Science Study Management

### `GET /api/v1/study/hsc/formulas`
Search and filter the 19 pre-seeded HSC Science formulas.
- **Query Parameters**: `subject` (`Physics`, `Chemistry`, `Higher Mathematics`, `Biology`), `q` (keyword)
- **Response `200 OK`**:
```json
{
  "count": 1,
  "formulas": [
    {
      "formula_id": "phy_03",
      "subject": "Physics",
      "paper": 1,
      "chapter": "Work, Energy & Power",
      "title": "Work-Energy Theorem",
      "latex_expression": "W_{net} = \\Delta K = \\frac{1}{2}m v_f^2 - \\frac{1}{2}m v_i^2",
      "description": "Net work done equals change in kinetic energy."
    }
  ]
}
```

### `POST /api/v1/study/hsc/drill/generate`
Generate an interactive drill session for a given subject.
- **Query Parameters**: `subject` (e.g. `Physics`), `count` (default: 5)

### `POST /api/v1/study/hsc/drill/evaluate`
Evaluate submitted answers and log study session.
- **Request Body**:
```json
{
  "answers": {"q_phy_01": 0, "q_phy_02": 0},
  "duration_minutes": 10
}
```
- **Response `200 OK`**:
```json
{
  "session_id": "ses_ea156e8f1fbf",
  "total_questions": 2,
  "correct_answers": 2,
  "score_percent": 100.0
}
```

---

## 9. Autonomous System Tools & OS Sandbox

### `GET /api/v1/tools`
List available sandboxed tools (`system_info`, `cmd_exec`, `file_read`, `file_write`, `file_list`).

### `POST /api/v1/tools/execute`
Execute a sandboxed system tool with path confinement and command blacklisting.
- **Request Body**:
```json
{
  "tool_name": "system_info",
  "parameters": {}
}
```
- **Response `200 OK`**:
```json
{
  "success": true,
  "data": {
    "os": "Windows",
    "cpu_percent": 1.5,
    "memory_used_percent": 79.2
  }
}
```

---

## 10. Neural Obsidian Voice Synthesis

### `POST /api/v1/voice/synthesize`
Synthesize text into a 24kHz/16-bit PCM WAV audio stream with resonant baritone DSP filters.
- **Authentication**: Required (`voice:synthesize` or `admin` scope)
- **Request Body**:
```json
{
  "text": "All N.O.I.R. subsystems operating within baseline parameters."
}
```
- **Response `200 OK`**:
  - `Content-Type`: `audio/wav`
  - `X-Voice-Identity`: `N.O.I.R. Obsidian Voice`
  - Body: Binary WAV data.
