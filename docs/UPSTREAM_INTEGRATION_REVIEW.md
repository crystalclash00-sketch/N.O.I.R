# N.O.I.R. — Upstream Integration Review & Master Build Plan

Updated: 2026-11-29

This document records how the owner-selected references should influence N.O.I.R. without turning N.O.I.R. into an unsafe code dump or mixing incompatible licenses. The target is one independently maintained Windows + Android product with a first-party backend, local-first defaults, optional owner-authorized providers, and a permissioned agent runtime.

## Executive decision

Use **OpenJarvis as the local-first inference and evaluation reference**, **Rome as the persistent capability/app/action architecture reference**, **MuseAI-Skills as a workflow-documentation reference only**, **Nixi as a compact desktop interaction and local dictation UX reference**, **Mark-LVII as a real-time multimodal interaction reference only**, and **EricTechPro/JARVIS as a screen-awareness and second-brain safety reference**.

Do not combine all repositories wholesale. Reuse code only after checking the exact file's license, dependencies, security posture, platform compatibility, and attribution obligations. Keep N.O.I.R.'s existing first-party API and app architecture as the integration boundary.

## Reference-by-reference review

| Reference | Useful ideas for N.O.I.R. | Reuse decision |
|---|---|---|
| [OpenJarvis](https://github.com/open-jarvis/OpenJarvis) | Local-first model/engine adapters, agent modes, tools + memory, skill discovery, resource/latency/energy evaluation, trace-based improvement. | Apache-2.0 is compatible with N.O.I.R.'s Apache-2.0 direction. Reuse selected code only after file-level review; preserve notices and mark modifications. Do not import the entire framework blindly. |
| [Rome](https://github.com/rome-os/rome) | Durable typed actions, skills, agents, hooks, app manifests, app-private data, reusable workflows, persistent jobs and approval checkpoints. | Repository LICENSE declares MIT. Selected modules may be reusable with copyright/license notice retained. First map runtime boundaries and test dependencies. |
| [MuseAI-Skills snapshot](https://github.com/win4r/MuseAI-Skills) | Skill authoring, task routing, scoped connector manifests, explicit preconditions, approval, failure reporting and artifact verification. | The repository describes itself as a partial environment snapshot, not a complete source release; binary contents and provenance are not independently verified, and no root LICENSE was found during this review. Treat as read-only research. Do not copy skill text, binaries, credentials, or bundled dependencies into N.O.I.R. until each item has a clear license and provenance. |
| [Nixi](https://heynixi.app/) | Compact floating/notch assistant, global hotkey interaction, local dictation, clipboard shelf, quick system controls, language-aware speech input, visible local-vs-cloud distinction. | Product/UX reference only; no source repository was supplied. Reimplement independently in N.O.I.R. UI/native services. Avoid copying branding, artwork, or proprietary implementation. |
| [Mark-LVII](https://github.com/FatihMakes/Mark-LVII) | Live voice loop, multimodal session design, provider switching, explicit indication of where audio/text are sent, desktop automation concepts. | Its repository LICENSE is CC BY-NC 4.0 (non-commercial). Do not copy its source into N.O.I.R.'s Apache-2.0 distributable. Use only high-level ideas and independently implement. Its Gemini Live path is cloud-based; it is not proof of fully offline real-time speech. |
| [EricTechPro/JARVIS](https://github.com/EricTechPro/jarvis) | Screen context, visible screen-share state, visual pointer/annotation, second-brain folder conventions, explicit tool approvals, default-deny computer actions. | AGPL-3.0. Current N.O.I.R. branch has not imported its source. Keep reference-only unless the project owner deliberately chooses an AGPL-compatible distribution strategy. |
| [HeyNixi website](https://heynixi.app/) | Voice-first desktop entry point, command/dictation split, local-first positioning and lightweight UI. | Reference only, not a backend/API or code library. |

## Proprietary model and product access

The following are separate consumer products and cannot be treated as drop-in backend SDKs just because their websites are available:

- ChatGPT: `https://chatgpt.com/`
- Gemini: `https://gemini.google.com/app`
- Grok: `https://grok.com/`
- Claude: `https://claude.ai/new`
- Meta AI: `https://www.meta.ai/`
- DeepSeek: `https://www.deepseek.com/en/`
- Claude Code: `https://claude.com/product/claude-code`
- Google Antigravity: `https://antigravity.google/`
- Muse: `https://muse.ai/`

N.O.I.R. must not scrape authenticated web-app sessions, automate login to evade product limits, reuse browser cookies, or pretend a consumer subscription is an API key. Where a vendor offers an official API or supported integration, add a dedicated adapter with the owner's credentials, clear cost/privacy disclosure, rate-limit handling and per-request opt-in. A provider failure must not silently send private content to another provider. Local mode remains the default.

## Target architecture

```text
Windows / Android / Web UI
  ├─ Planet Core + compact floating assistant surface
  ├─ Chat, live voice, dictation and conversation controls
  ├─ Skills and agent task timeline
  └─ Screen-share and action approval panels
          |
          v
N.O.I.R. First-Party Runtime API
  ├─ Auth, device pairing and health/readiness
  ├─ Conversation/session store + user-controlled memory
  ├─ Provider/engine capability registry
  ├─ Agent orchestrator + delegated workers
  ├─ Skills registry (instructions, never permissions)
  ├─ Typed tool registry + approval broker + audit log
  ├─ Durable job queue + routine scheduler
  ├─ Streaming STT / LLM / TTS pipeline
  ├─ Multimodal adapters (image/audio/screen)
  └─ Isolated task workspace (never host-shell fallback)
          |
          ├─ Local: Ollama / llama.cpp / compatible local engines
          └─ Optional: owner-configured official provider APIs
```

The backend is a managed service, not a browser tab. Windows should supervise the sidecar, expose readiness, restart recoverable failures and shut down cleanly. Android must connect to a paired reachable host or a supported on-device runtime; Android `localhost` is the phone, not the PC. A powered-off computer cannot answer requests.

## Voice: first bug fix and target behavior

### Confirmed default-engine defect

The current voice route's Pydantic request default was `engine="elevenlabs"`, while the shared desktop/mobile client sends an engine selected from local storage. Its previous fallback was also `"elevenlabs"`. A request that omitted an explicit selection could therefore enter the external ElevenLabs branch, require external consent/credentials, and fail instead of using the already-implemented local Kokoro engine.

This branch changes both defaults to `local`. The voice identity endpoint now reports whether optional ElevenLabs credentials and a voice ID are configured instead of advertising a hard-coded unrelated voice ID. Local Kokoro remains the default and does not require an ElevenLabs key.

### Remaining voice work

- Add a persistent streaming speech session with push-to-talk and explicit wake-word opt-in; never imply the microphone is active when it is not.
- Add barge-in: stop current playback immediately when the user starts speaking.
- Use actual streaming STT and streaming TTS where the selected model supports them; keep turn-based fallback for unsupported devices.
- Add Bengali and Banglish evaluation, not just an English-only benchmark. Clearly report which language/model is active.
- Keep local voice assets checksum-verified and downloaded once. Show first-run download size and model readiness.
- Keep external synthesis behind an explicit per-session consent switch.
- The selected ElevenLabs voice ID `Hsmirri4X6khvaZNtgT5` is only a provider reference. A voice ID/API key is not a downloadable model. Do not claim a local clone or distribute one without the speaker's permission, provider permission, source recordings/model export and compatible redistribution rights.
- Do not store provider keys in frontend source, localStorage, logs, commits or release artifacts. Use a protected backend secret store/environment configuration.

## Desktop and mobile parity

### Desktop

- Keep the living planet as the primary identity.
- Add a small movable/floating assistant surface and global hotkey entry, with an explicit setting to enable it.
- Add a command mode (open app, timer, find file, selected system controls) and a separate dictation mode (transcribe into the focused text field).
- Build clipboard shelf and quick widgets only with user-controlled local storage and clear delete controls.
- System controls must use documented OS APIs and ask before consequential changes.

### Android

- Use a real Android foreground service only for user-enabled ongoing tasks such as a live voice session.
- Request OS microphone/screen-capture permissions at the moment they are needed, show persistent indicators and provide a Stop control.
- Do not promise a desktop-style global overlay where Android does not permit it.
- Pair the phone with the PC backend securely; do not expose an unauthenticated backend to the public internet.

## Agent capabilities and action policy

- A skill describes how to perform a task; it cannot grant permissions.
- Every tool has a typed input/output contract, timeout, resource budget and audit event.
- Reading a user-selected file is different from scanning the whole disk.
- File writes, shell commands, mouse/keyboard control, message sending, purchases and account changes require a clear preview and explicit approval.
- Screen capture is off by default, visibly indicated while active and stoppable at any time.
- Run untrusted code only in an isolated disposable workspace. If isolation is unavailable, fail closed rather than falling back to the host.
- Provide Stop/Cancel for every long-running task and preserve partial outputs on cancellation.
- Never silently switch to a hosted provider or cloud computer after a local failure.

## Hardware and honest capability targets

The owner's known development PC is a Ryzen 5 5600G with integrated Radeon graphics and 8 GB RAM. That is a constrained local inference target. N.O.I.R. should:

- Offer a small quantized local model profile and low-memory mode.
- Keep model downloads optional and explain disk/RAM requirements before installation.
- Avoid running multiple large models concurrently on this machine.
- Use local CPU speech recognition and TTS models sized for the target device.
- Let optional remote models improve difficult tasks only after the owner explicitly enables them.
- Benchmark time-to-first-token, speech latency, RAM peak, CPU use, cancellation and task success on the actual hardware.

N.O.I.R. cannot honestly promise parity with all frontier models, 24/7 availability while every host is powered off, or universal zero-cost access to proprietary services.

## Delivery sequence

1. **Stabilize the runtime:** make local chat and local voice defaults, fix sidecar health/readiness, device pairing and clear diagnostics.
2. **Voice loop:** real STT, streaming playback, barge-in, Bengali/Banglish test suite and explicit provider settings.
3. **Provider adapters:** formal capability contract, official API adapters, secrets handling, consent and cost display.
4. **Agent runtime:** typed actions, approval broker, cancellation, durable jobs, specialist delegation and task timeline.
5. **Skills:** import only reviewed, licensed skills; add versioning, tests and per-skill provenance.
6. **Screen understanding:** native capture permission, visible state, local vision first, annotations and no automatic clicking.
7. **Computer actions:** limited allowlisted actions first; preview and approval before each action; isolated workspace for code.
8. **Floating UI and mobile:** desktop hotkey/notch/floating core, Android pairing and foreground-service lifecycle.
9. **Release quality:** unit/integration tests, Windows signed installer, Android production signing, privacy review and real-device validation.

## Acceptance gates

A feature is not called complete until its tests and platform checks pass. For each capability record:
- implemented / documented / experimental / unavailable;
- supported platforms and model/provider;
- required permissions and whether data leaves the device;
- expected hardware and network needs;
- automated test result and manual device-test result;
- failure, cancellation and recovery behavior.

Do not label a build production-ready based only on a successful source commit or a green unit-test workflow.
