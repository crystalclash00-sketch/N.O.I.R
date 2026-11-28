# N.O.I.R. System Architecture & Technical Specification
**Neural Orchestration, Intelligence & Response**
*Autonomous, Sovereign, Hybrid Multi-Agent Personal AI Ecosystem*

---

## 1. System Overview & Core Principles

**N.O.I.R.** is an autonomous, sovereign personal AI assistant built from the ground up to operate with zero dependencies on commercial, paid AI APIs. N.O.I.R. combines low-latency local neural models, an intelligent 3-tier cognitive router, a 384-dimensional persistent memory store, an asynchronous multi-agent DAG task swarm, personal executive assistance, HSC Science study management, sandboxed OS automation, and a custom 24kHz baritone neural acoustic voice identity.

### Fundamental Architectural Tenets:
1. **System Identity**: Strictly `N.O.I.R.`. Developer CLI identity is `noir`.
2. **Zero Paid AI Mandate**: 100% free/open-source local and edge execution. No mandatory reliance on paid OpenAI, Anthropic, Cohere, or Google API keys.
3. **First-Party Owned API**: Complete data sovereignty. N.O.I.R. owns its REST endpoints, authentication tables, and SQLite database in Write-Ahead Logging (`WAL`) mode.
4. **Hardware-Conscious Runtime**: Engineered for low-memory host machines (AMD Ryzen 5 5600G 6C/12T, 7.3 GB visible RAM). Enforces a 650 MB safety reserve via `MemoryGuard` and caps parallel background workers at 2 (`Semaphore(2)`).
5. **Decoupled Modality**: Voice synthesis and speech recognition run independently of conversational memory and agent dispatch loops.

---

## 2. Global Architecture Diagram

```mermaid
flowchart TD
    subgraph Clients["Multi-Platform Clients & User Interfaces"]
        Tauri["Windows Desktop App\n(Tauri v2 + React 19)"]
        Capacitor["Android Mobile App\n(Capacitor v6 + Offline Sync)"]
        CLI["Developer CLI & REPL\n(Click + Rich 'noir')"]
    end

    subgraph SecurityEdge["Edge Gateway & Security Layer"]
        CFWorker["Cloudflare Worker Edge Proxy\n(Rate Limiting & Edge Routing)"]
        AuthShield["Cryptographic Auth Manager\n(SHA-256 Hashed 'noir_sk_...' Keys)"]
    end

    subgraph GatewayCore["First-Party Gateway Core (FastAPI)"]
        App["FastAPI Application Core\n(CORS, Error Handlers, Dependency Injection)"]
        DB[(SQLite WAL Database\nForeign Keys + Auto-Checkpoint)]
    end

    subgraph Intelligence["Cognitive Routing & Memory Subsystem"]
        MemGuard["MemoryGuard\n(Host RAM Telemetry & Safety Buffer)"]
        Router["3-Tier Cognitive Hybrid Router\n(Tier 1 Local / Tier 2 Free / Tier 3 Consensus)"]
        MemStore["Persistent Vector Memory\n(MiniLM 384-dim Dense Embeddings)"]
    end

    subgraph SwarmCore["Master-of-Experts Autonomous Swarm"]
        DAG["Topological Kahn's DAG\n(Cycle-Checked Task Decomposition)"]
        Scheduler["SwarmScheduler\n(Semaphore(2) Resource-Capped Execution)"]
        Agents["Expert Agent Registry\n(Orchestrator, Planner, Researcher, Coder, Architect, QA)"]
    end

    subgraph DomainExecutive["Executive Domain Services"]
        Secretary["Personal Secretary\n(Routines, Reminders, Executive Agenda)"]
        HSC["HSC Science Study Vault\n(19 LaTeX Formulas, Syllabus, Drills)"]
        Tools["Autonomous System Tools\n(PathSandbox + Execution Guardrails)"]
        Voice["N.O.I.R. Obsidian Voice\n(24kHz Baritone Acoustic DSP Pipeline)"]
    end

    Clients --> CFWorker
    CFWorker --> AuthShield
    AuthShield --> App
    App --> DB
    App --> MemGuard
    App --> Router
    App --> MemStore
    App --> SwarmCore
    App --> DomainExecutive

    Router --> MemStore
    SwarmCore --> Agents
    Scheduler --> DAG
```

---

## 3. Subsystem Breakdown & Contracts

### 3.1 Security & Authentication Layer
- **Key Format**: High-entropy keys prefixed with `noir_sk_` (e.g., `noir_sk_abcdef...`).
- **Cryptographic Storage**: Raw keys are shown to the operator once upon issuance and stored in the database exclusively as cryptographic SHA-256 hex digests.
- **Role-Based Access Control (RBAC)**: Fine-grained scopes enforce least-privilege operations:
  - `chat`: Direct inference and cognitive chat queries.
  - `memory:read`, `memory:write`: Access and modification of persistent facts.
  - `swarm:manage`: DAG job submission, pausing, and task status inspection.
  - `tools:execute`: Sandboxed command line and system file execution.
  - `voice:synthesize`: Neural voice audio synthesis.
  - `admin`: Superuser access with complete administrative sovereignty.

### 3.2 3-Tier Cognitive Hybrid Router
The cognitive router selects the most efficient, privacy-preserving execution model dynamically based on query complexity and available host memory:

```mermaid
flowchart TD
    Query[User Directive / Chat Prompt] --> Guard{MemoryGuard Check\nAvailable RAM >= 650MB?}
    Guard -- No --> Fallback[Fallback: Degraded Mode / Offline Standby]
    Guard -- Yes --> Assess[Complexity Evaluator\nKeyword Density, Reasoning Depth]
    Assess --> Choice{Routing Decision}

    Choice -- "Standard / Offline" --> Tier1["Tier 1: Sovereign Local Ollama / GGUF\n(qwen2.5:1.5b / deepseek-r1:1.5b)"]
    Choice -- "High Complexity" --> Consent{User Consented to\nExternal Free Tier?}
    Consent -- No --> Tier1
    Consent -- Yes --> Tier2["Tier 2: External Free-Tier Gate\n(HuggingFace / Groq / OpenRouter)\n*Zero Paid Keys - Auto Credential Stripping*"]
    Choice -- "Consensus Mode" --> Tier3["Tier 3: Multi-Model Consensus Engine\nParallel Voting & Cross-Synthesis"]
```

- **Credential Stripping**: Before any payload is dispatched to an external free endpoint, all environment tokens, API keys, passwords, and private identifiers are sanitized via regex substitution.
- **Privacy Consent Gate**: External routing throws `PermissionError` unless the caller explicitly sets `consent_external=True`.

### 3.3 Persistent Unified Memory & 384-dim Embeddings
- **Dense Embedding Model**: `all-MiniLM-L6-v2` generating 384-dimensional unit-normalized float vectors.
- **Fallback Embedding**: Deterministic zero-dependency hash-based pseudo-embedding generator ensuring uninterrupted operations even if heavy ML libraries are uninstalled.
- **Cosine Similarity Engine**: In-memory and SQLite-backed dot product ranking for top-$k$ contextual grounding.
- **Context Assembler**: Injects the top relevant facts directly into conversational prompts before execution. Memory operates independently of voice chat.

### 3.4 Master-of-Experts Autonomous Swarm
- **DAG Execution Engine**: Implements Kahn's algorithm for topological sorting and cycle detection. Validates that tasks only execute when all ancestor tasks have completed successfully.
- **Concurrency Control**: Enforces `asyncio.Semaphore(2)` to protect host CPU and RAM resources from thrashing.
- **Expert Agents**:
  1. `Orchestrator`: High-level goal interpretation and user dialogue.
  2. `Planner`: Decomposes high-level objectives into validated topological DAG task schemas.
  3. `Researcher`: Information extraction, query synthesis, and note gathering.
  4. `Coder`: Clean modular code generation and algorithmic implementations.
  5. `Architect`: System design, interface definitions, and component contracts.
  6. `QA`: Automated verification, unit test execution, and regression checking.

### 3.5 Personal Secretary & HSC Science Study System
- **Personal Secretary**: Manages recurring daily routines (e.g., morning study sessions at 06:30) and timestamped deadline reminders. Compiles an executive summary agenda for quick daily briefings.
- **HSC Science Study System**: Comprehensive syllabus and formula vault targeting Higher Secondary Certificate (HSC) Science students (Physics, Chemistry, Higher Mathematics, Biology):
  - **19 Pre-Seeded Formulas** with full LaTeX representations (Newtonian mechanics, Work-Energy theorem, Gravitation, Carnot efficiency, Differentiation, Integration by parts, etc.).
  - **Interactive Drills**: Generates targeted multiple-choice question sets with automated grading, percentage scoring, and session history tracking.

### 3.6 Autonomous OS Tools & Security Sandboxing
- **Path Confinement (`PathSandbox`)**: Confines file access strictly within designated root directories. Intercepts and rejects directory traversal attacks (e.g., `../../etc/shadow` or `..\Windows\System32`).
- **Command Guardrails (`ExecutionGuardrails`)**: Enforces strict regex blacklists blocking high-risk commands (`del /s /q`, `format`, `rmdir /s`, `rm -rf`, `fork bomb`, `shutdown`). Blocks write access to critical OS paths.

### 3.7 N.O.I.R. Obsidian Neural Voice
- **Identity Profile**: *N.O.I.R. Obsidian Voice* — Resonant Articulate Baritone.
- **DSP Filter Pipeline**:
  - Sample Rate: 24,000 Hz (24kHz), 16-bit Linear PCM, Mono.
  - Low-Shelf Warmth: +3.5 dB boost centered at 150 Hz ($Q = 0.707$).
  - Articulation & Presence: +2.0 dB bell boost centered at 3,200 Hz ($Q = 1.2$).
  - Dynamics: Soft knee compression (2.5:1 ratio, 5ms attack, 50ms release).
- **Decoupled Architecture**: Speech recognition (STT) and speech synthesis (TTS) operate as dedicated services without mutating or polling memory state.

---

## 4. Multi-Platform Client Synchronization

```mermaid
sequenceDiagram
    participant Client as Desktop / Mobile Client
    participant Gateway as N.O.I.R. REST Gateway
    participant DB as SQLite WAL Database

    Note over Client,Gateway: Incremental Sync via Pull & Push Protocol
    Client->>Gateway: POST /api/v1/sync/push {items: [...]}
    Gateway->>DB: UPSERT INTO client_sync_log
    Gateway-->>Client: 200 OK {synced: N}

    Client->>Gateway: GET /api/v1/sync/pull?since_timestamp=1700000000
    Gateway->>DB: SELECT * FROM client_sync_log WHERE updated_at > ?
    DB-->>Gateway: Result Rows
    Gateway-->>Client: 200 OK {changes: [...], timestamp: 1700000500}
```

Both the Windows Desktop application (Tauri v2 + React 19) and Android Mobile application (Capacitor v6) share the exact same first-party API endpoints and SQLite synchronization schema.
