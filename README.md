# N.O.I.R.
## Neural Orchestration, Intelligence & Response
### Autonomous Hybrid Multi-Agent AI Ecosystem
**Independent Identity • First-Party Permanent API • Local-First Intelligence • Eldrin Streaming Voice • Windows + Android**

---

## 1. System Overview

**N.O.I.R.** is a complete, independent, autonomous multimodal personal AI ecosystem. It unifies advanced AI reasoning, autonomous task orchestration, persistent long-term memory, academic research coaching, software architecture, personal secretary workflows, and computer automation into one cohesive architecture.

N.O.I.R. is built with absolute adherence to the **Zero-Paid-API Doctrine**:
- **Local-First, No Mandatory AI Subscription:** N.O.I.R. defaults to local Ollama and works without hosted-provider credentials. Optional Gemini, OpenAI, Claude, Grok, and DeepSeek API adapters can be enabled with owner-supplied credentials and explicit per-request consent.
- **Local-First Sovereignty:** Runs primary intelligence on quantized open-source models (Ollama / llama.cpp) directly on host hardware. Hosted providers are optional and never silently selected.
- **First-Party Permanent API:** N.O.I.R. owns and controls its API endpoints, authentication keys, database schema, and synchronization bridges.
- **Streaming Neural Voice:** ElevenLabs Eldrin uses the Flash v2.5 streaming endpoint and begins speaking completed response sentences while the model is still generating. Local Kokoro remains the offline fallback. ElevenLabs requires an owner-configured backend API key; speech text is sent to the selected provider.
- **Desktop & Mobile Parity:** Dedicated native Windows client (Tauri v2 + React 19) and Android mobile client sharing unified state.

---

## 2. Core Architectural Components

- **Cognitive Hybrid Multi-Model Router (`src/noir/router/`):** Intelligently routes tasks between Tier 1 (local offline GGUF core), Tier 2 (optional user-authorized external bridges), and Tier 3 (consensus synthesis mode).
- **Asynchronous Task Swarm (`src/noir/swarm/`):** DAG-based scheduler that decomposes complex objectives and executes parallel tasks without freezing the main interface or voice loop.
- **Specialized Master-of-Experts (`src/noir/agents/`):** 26 specialized agents covering Software Architecture, Study Mentorship (Bangladesh HSC Science), Personal Secretary, Media Production, Research, and OS Automation.
- **Unified Persistent Memory (`src/noir/memory/`):** Relational facts and semantic vector index stored in SQLite (WAL mode), decoupled from voice/chat sessions.
- **Obsidian Aura Interface (`apps/desktop/`, `apps/mobile/`):** Premium holographic reactor UI styled in Obsidian Black (`#08090D`) with neon cyan and electric purple telemetry accents.

---

## 3. Getting Started

Detailed installation, hardware optimization, and deployment procedures are documented in [SETUP_NOIR.md](SETUP_NOIR.md).

The upstream licence review, architecture choices, and phased integration plan are documented in [UPSTREAM_INTEGRATION_AND_ROADMAP.md](docs/UPSTREAM_INTEGRATION_AND_ROADMAP.md).

### Quick CLI Usage
```bash
# Check system health and hardware headroom
noir status

# Run diagnostic checks
noir doctor

# Start the local First-Party API sidecar
noir serve --port 8000

# Open interactive terminal session
noir chat
```

---

## 4. Upstream Attribution & Open-Source Licensing

N.O.I.R. builds upon foundations developed by the open-source community, including select components adapted from the Apache-2.0 licensed OpenJarvis project. Complete license disclosures, copyright notices, and third-party attributions are preserved in [LICENSES.md](LICENSES.md).
