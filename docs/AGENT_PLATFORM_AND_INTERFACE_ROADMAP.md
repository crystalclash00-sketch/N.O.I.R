# N.O.I.R. Agent Platform, Live Runtime & Interface Roadmap

## Reference reviewed

The owner requested that N.O.I.R. learn from [Anil-matcha/suparagent](https://github.com/Anil-matcha/suparagent). The reviewed repository declares Apache-2.0. N.O.I.R. is also Apache-2.0. This permits compatible reuse subject to preserving license and NOTICE obligations, attribution, and marking modified files. This roadmap records the architecture to adapt; it does not claim that Suparagent source has been wholesale imported. Reuse individual modules only after dependency, security, platform and license review.

Useful patterns identified in Suparagent's public documentation:
- A common engine adapter contract, rather than hard-coding every model into the chat UI.
- Agents with persistent instructions, workspace boundaries and isolated conversations.
- Skills as explicit, reusable instruction packages that do not grant tools or permissions.
- Delegated specialist work, with visible job state and return of results to a lead agent.
- Scheduled routines that run through the same approval and execution lifecycle as ordinary turns.
- Agent computers isolated from the host, with no silent fallback from a failed sandbox to the host.
- Per-tool approval cards, durable activity history and explicit stop/cancel behavior.

Reference documents reviewed: `docs/ENGINES.md`, `docs/SKILLS.md`, `docs/TEAMS.md`, `docs/COMPUTERS.md`, `docs/ROUTINES.md`, and `docs/CAPABILITIES.md` in the upstream repository.

## Current implementation truth

### Implemented in this change
- The chat API now has a local SSE path that forwards actual Ollama generation chunks as they arrive.
- The cognitive router exposes a local streaming route.
- The desktop chat client consumes SSE events and renders partial assistant text while generation continues.
- The Ollama stream adapter now surfaces connection/HTTP/invalid-frame failures instead of inventing an offline response and presenting it as generated speech/text.

### Still incomplete
- The current local inference baseline is Ollama with Qwen 2.5 1.5B/3B profiles. This is not equivalent to frontier hosted models.
- External provider integration is not a complete provider catalogue; the current Tier 2 connector is a placeholder bridge.
- The current frontend still needs robust conversation history persistence, stream cancellation, retry/resume, and mobile device pairing/discovery.
- Voice is still Kokoro ONNX plus browser fallback; it is not a verified clone of the selected ElevenLabs voice. The voice reference ID alone is not a downloadable model.
- The screen-awareness document describes a target design; native Windows capture and Android MediaProjection are not yet implemented.
- Agent/skills/routine/tool concepts need a unified permission-aware runtime before the UI can claim they are autonomous capabilities.

## Target architecture

```text
Desktop / Android UI
  |  authenticated local network session + streaming events
  v
N.O.I.R. Runtime API
  |-- Conversation/session store and memory
  |-- Cognitive router + model/engine adapters
  |-- Agent runtime + specialist delegation
  |-- Skills registry (instruction bundles only)
  |-- Tool registry + permission/approval broker
  |-- Routine scheduler + durable job queue
  |-- Voice pipeline (streaming STT/TTS)
  |-- Multimodal input adapters (image/audio/screen)
  v
Local model runtime (Ollama / compatible engines)
  + optional owner-connected providers (explicit opt-in)
  + isolated task computer (opt-in sandbox)
```

The runtime should be a managed application service, not a browser tab pretending to be a server. On Windows, the desktop installer should start and supervise the backend process, expose health/readiness, restart on recoverable failure, and stop cleanly on app quit. Android should connect to a paired, reachable host or use on-device inference where practical; Android localhost is the phone itself, not the PC. A powered-off PC cannot serve requests.

## Model and provider system

Define one adapter interface for:
- capability discovery (text, image, audio, tool use, streaming, context window);
- availability/readiness and model catalog;
- non-streaming and streaming generation;
- cancellation and timeouts;
- safe structured tool-call proposals;
- token/latency/resource reporting.

Initial local engine: Ollama. Additional compatible engines can include LM Studio and other OpenAI-compatible local endpoints. Provider-specific engines may be connected by the owner where their terms and account permissions allow. Do not scrape private APIs, reuse another product's credentials, or claim official access without a supported integration. External routing must remain opt-in and show which content leaves the device.

## Skills and agent tools

A skill is reviewed guidance, not executable code and not an authorization grant. Proposed built-in skill packs:
- research and source comparison;
- software engineering, debugging and code review;
- project planning and task decomposition;
- documents, spreadsheets and presentations;
- study/tutoring and quiz generation;
- personal secretary, reminders and routines;
- image/prompt workflows;
- file and knowledge-base analysis.

Tools should be separate, typed capabilities: browser search, selected-file read, draft-file write, code workspace, calendar/reminder, image generation, and system status. Every tool call has a declared input schema, bounded execution, an audit event, and an approval mode. Skills cannot turn on microphone/screen capture, read arbitrary files, execute shell commands, send messages, or spend money.

## Permission and execution model

Default-deny for consequential operations. Use explicit owner controls for microphone, screen sharing, file writes, shell/terminal, browser sessions, app control, and external providers. Display the exact proposed action, target and data scope before approval. Use a per-agent workspace and a disposable isolated computer for untrusted code. A failed sandbox must fail closed, never fall back to host execution. Include Stop/Cancel, timeout, resource limits, network policy, and a durable action log.

## Voice requirements

- Preserve the selected ElevenLabs voice ID as a reference only: `Hsmirri4X6khvaZNtgT5`.
- Do not ship or distribute a clone unless the owner has the required cloning and redistribution permission and an exportable model.
- Prefer a licensed local neural voice model with natural prosody; keep the model in the user's app-data directory and verify downloads.
- Never silently switch to a low-quality browser voice. If local synthesis fails, clearly show the failure and allow the owner to choose a device voice explicitly.
- Use streaming playback/chunking only when the TTS model supports it without cutting words or flattening prosody.
- Test with the same greeting, conversational paragraphs, names, numbers and Bengali/English mixed speech on supported devices.

## Interface direction

The YouTube Shorts reference URL was supplied, but automated inspection did not provide reliable frame-level access. Do not claim a pixel-perfect recreation. Use the requested original sci-fi direction:
- central animated living planet/orb with layered orbital rings and restrained glow;
- distinct states for idle, listening, thinking, speaking, tool-running, approval-needed and offline;
- sci-fi controls with clear labels and accessible hit areas;
- live response text and activity timeline around the planet;
- compact mobile layout that prioritizes the planet, transcript and composer;
- reduced-motion mode, keyboard navigation, screen-reader labels and battery-aware animation;
- persistent connection, microphone and screen-sharing indicators;
- avoid decorative animation that blocks text, drains mobile battery or obscures controls.

## Delivery phases and acceptance criteria

### Phase 1 — Runtime and live chat
- Backend process lifecycle and health checks.
- Real SSE token streaming on desktop and mobile.
- Cancellation and recoverable reconnect behavior.
- No fake offline answers; show a truthful offline/error state.
- Tests for fragmented SSE frames, Unicode, errors and client disconnects.

### Phase 2 — Model adapters and context
- Adapter registry and capability metadata.
- Conversation history and context-window management.
- Optional provider setup with encrypted credentials and explicit data-sharing consent.
- Local-first routing and transparent model labels.

### Phase 3 — Agents and skills
- Persistent agent profiles and workspaces.
- Skill import/preview/review/enable lifecycle.
- Delegation DAG with progress, stop, retry and failure recovery.
- Skills never grant permissions.

### Phase 4 — Tools, computers and routines
- Typed tool registry and approval broker.
- Isolated local task computer and browser automation.
- Durable routines with timezone, pause/resume and missed-run policy.
- Audit log and fail-closed behavior.

### Phase 5 — Multimodal and voice
- Image-aware chat and local vision model.
- Push-to-talk STT, streaming TTS, interruption and playback queue.
- Screen capture only after OS permission with persistent indicator and stop control.
- Evaluate naturalness on real PC and Android hardware.

### Phase 6 — Product qualification
- Windows and Android device testing, accessibility and performance.
- Signed release artifacts and checksums.
- Security review of every tool and external provider.
- Publish a capability matrix distinguishing implemented, tested, experimental and planned features.

## Hardware and availability constraints

The current target PC profile discussed for N.O.I.R. has 8 GB RAM and integrated graphics. This limits simultaneous local model size and multimodal workloads. Start with small quantized models, unload idle models, cap context and concurrency, and report memory pressure rather than claiming frontier-level performance. Full-time availability requires a powered host or an explicitly configured hosted service; no software can answer while every device and host is off.
