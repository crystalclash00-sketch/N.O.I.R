# N.O.I.R. Upstream Integration & Capability Roadmap

This document records a licence-aware review of the projects and products selected for N.O.I.R. It separates reusable code, architecture ideas, external services, and capabilities that still need native implementation.

## Integration principles

1. N.O.I.R. remains an independently branded application with one shared backend contract for Windows and Android.
2. Reuse source code only when the exact component and licence permit it. Preserve copyright, licence, and third-party notices.
3. Treat skill files and model prompts as untrusted instructions. A skill may describe a workflow; it never grants tool permissions.
4. Every remote model or speech provider is optional, explicitly selected, and clearly disclosed. Credentials stay in backend secrets or the operating-system credential store, never in frontend source or Git.
5. Local mode must not silently fall back to a paid provider. Remote-to-local fallback is permitted and must be visible.
6. Computer actions require a narrow tool allowlist, preview, and approval. Screen capture must be user-started, visibly active, and easy to stop.
7. Report features as implemented, documented, or unimplemented accurately. A UI control is not proof that its backend capability exists.

## Upstream review

| Reference | What is useful to N.O.I.R. | Licence / access finding | Decision |
|---|---|---|---|
| [OpenJarvis](https://github.com/open-jarvis/OpenJarvis) | Local-first inference engines, agent interfaces, model registry, memory, traces, evaluation and provider abstraction | Apache-2.0 | Compatible source reuse is possible with attribution and preservation of notices. Prefer adapting small, well-isolated primitives rather than importing the entire research framework. |
| [Rome](https://github.com/rome-os/rome) | Persistent agent runtime, reusable actions, event-driven routines, memory, apps, approval boundaries and self-hostable workflows | Repository root declares MIT | Suitable for selective reuse after reviewing each file and its dependencies; retain MIT notices. The Rome Cloud product is separate from the self-hosted repository. |
| [Mark-LVII](https://github.com/FatihMakes/Mark-LVII) | Real-time audio session design, persistent routines, background task checkpoints, screen context, browser/file workflows and hardware telemetry | CC BY-NC 4.0; non-commercial restriction | Do not copy or adapt source into the Apache-2.0 N.O.I.R. distribution. Use only high-level product ideas and implement independently unless a separate written licence is obtained. |
| [EricTechPro/JARVIS](https://github.com/EricTechPro/jarvis) | Explicit screen-share lifecycle, visual pointers, second-brain notes, tool approval defaults and local model routing | AGPL-3.0 | Reference-only for this Apache-2.0 branch. Do not copy source without a deliberate relicensing/AGPL compatibility decision. |
| [Roamies](https://github.com/KenKaiii/Roamies) | Low-latency voice UX, floating companion patterns, reminders and visual guidance | AGPL-3.0 | Reference-only. Reimplement compatible UX against N.O.I.R.'s own APIs; do not vendor its code or private voice assets. |
| [MuseAI-Skills](https://github.com/win4r/MuseAI-Skills) | Skill taxonomy, workflow descriptions, connector manifests and permission-aware task design | The archive states that it has no blanket licence and does not grant redistribution rights; it is an unofficial snapshot | Do not import or redistribute skill text, scripts, binaries or connector manifests. Independently author N.O.I.R. skills and require per-file provenance for any future contribution. |
| [Nixi](https://heynixi.app/) | Compact desktop presence, push-to-talk, dictation, OS widgets, quick controls and confirmation-before-send UX | Product website, not a source repository | Product research only; there is no source code here to borrow. Implement platform-native equivalents where supported. |

## Model and service connections

The following are separate services or developer tools, not source repositories that can be merged into N.O.I.R.:

- ChatGPT / OpenAI: connect through supported OpenAI API endpoints and user-authorized credentials.
- Gemini: connect through the supported Gemini API. Real-time audio requires a separately implemented Live API transport and its own permissions.
- Claude: connect through the Anthropic Messages API. Claude Code is a developer agent/tooling product, not a drop-in hosted chat model endpoint.
- Grok: connect through supported xAI API endpoints where account access permits.
- DeepSeek: connect through its supported API endpoint.
- Meta AI / Muse: do not claim an integration until an official supported developer API and terms are verified. A consumer website is not an API contract.
- Google Antigravity: treat as a developer environment, not a general-purpose model API. Do not scrape its private UI or reuse account sessions.
- muse.ai: distinguish the media-hosting product and the unofficial MuseAI-Skills archive; neither is automatically an available inference API.

Provider adapters must be individually tested for model names, streaming, tool calls, image/audio support, rate limits, and error handling. Provider subscriptions do not automatically grant API access.

## Target architecture

### A. Intelligence gateway

- Keep the current local Ollama route as the default.
- Maintain provider adapters behind one typed interface: capabilities, model discovery, health, generate, stream, and structured tool calls.
- Add capability-aware routing: do not send image/audio/tool requests to a text-only model.
- Add optional multi-model comparison only after individual calls succeed; label model provenance and disagreements.
- Add timeouts, cancellation, retry budgets, redacted diagnostics, and per-provider circuit breakers.
- Keep local-only mode deterministic: no cloud fallback without a new explicit choice.

### B. Live voice

- Separate capture, VAD/turn detection, STT, dialogue orchestration, TTS streaming, and playback into cancellable tasks.
- Support barge-in: a new user utterance stops current playback and cancels the prior response.
- Stream partial transcripts and speech chunks; do not wait for a full MP3/WAV before playing where the selected engine supports streaming.
- Preserve a local TTS/STT path and clearly report language limitations.
- Keep the ElevenLabs voice ID as an optional provider setting only. A voice ID is not a downloadable model. Any local voice clone requires lawful source recordings, explicit speaker permission, a redistributable model licence, and device testing.

### C. Skills and agent runtime

- Expand the built-in skill registry through independently authored, versioned skill manifests.
- Each skill declares inputs, outputs, capabilities, permissions, timeout, and verification steps.
- Skills are data/instructions, not executable code. External scripts and plugins run only through a separate sandbox and approval policy.
- Add delegated agents with bounded objectives, budgets, cancellation, checkpointing and durable task state.
- Add scheduled routines only with visible schedules, quiet hours, and a pause/disable control.
- Keep provenance and audit records for every tool invocation.

### D. Computer and screen awareness

- Windows: native OS screen/window picker, capture indicator, stop control, local frame processing, and a vision-capable model adapter.
- Android: OS MediaProjection consent flow and foreground notification; stop capture on revocation.
- Start with read-only visual understanding and drawn guidance. Do not enable arbitrary mouse/keyboard control by default.
- Expose app launch, file access, browser navigation, and system controls as separate narrow tools with individual approvals.
- Require a preview and confirmation for destructive, external, or irreversible actions.

### E. Persistent memory and task workspace

- Store user-approved notes, summaries, tasks and provenance in a local database.
- Support full-text search first; add embeddings only when model and storage resources permit.
- Keep raw imported files immutable by default and cite source passages in generated reports.
- Add retention controls, export, and deletion flows that cover derived summaries and indexes.

### F. Desktop/mobile experience

- Keep shared chat, settings, provider, skill and memory APIs.
- Use native OS integrations for push-to-talk, notifications, app launch, screen capture and floating UI; a mobile web page cannot guarantee desktop-style background execution.
- Show service state (backend, model, microphone, voice engine, provider, screen share) without implying that unavailable features are active.
- Test the Windows installer and Android package on actual devices before calling a feature complete.

## Current verified baseline

- The repository already contains a FastAPI backend, local Ollama chat route, local Kokoro ONNX TTS, optional ElevenLabs and Fish Audio adapters, a basic provider gateway, a curated skill registry, persistent memory components, and a React/Tauri/Capacitor client.
- The local chat route can stream local Ollama tokens through SSE.
- Outgoing ElevenLabs Eldrin speech now uses the Flash v2.5 HTTP streaming endpoint. The desktop/mobile chat buffers completed sentences from the live LLM token stream and starts streamed TTS while later sentences are still being generated. The browser MediaSource player consumes MP3 chunks progressively where supported; local Kokoro is the visible fallback. Incoming microphone recognition remains browser SpeechRecognition and turn-based, so this is not yet a full-duplex speech-to-speech agent.
- Eldrin is configured as the preferred ElevenLabs voice using its existing voice ID. The voice is accessed through the provider API; no local clone or downloaded speaker model is included. The backend key must be configured outside source control.
- Screen capture, multimodal vision inference, Android MediaProjection, full-duplex audio, voice interruption, arbitrary computer control, and floating mobile overlays are not yet verified as working end-to-end.
- A local model on an 8 GB RAM integrated-graphics PC cannot be assumed to match frontier cloud model quality or latency. Small quantized models and capability-aware fallback are required.

## Immediate engineering sequence

1. Replace sentence-by-sentence HTTP TTS requests with a persistent ElevenLabs text-input WebSocket session for smoother cross-sentence prosody and lower end-to-end latency.
2. Replace browser-only STT with an optional local/realtime transcription path and add VAD, barge-in, and interruption controls.
3. Test streamed playback and Eldrin voice access on Windows WebView2 and Android WebView devices; confirm account quota and voice permissions.
4. Add typed provider capability metadata and real streaming adapters one provider at a time.
5. Add permissioned screen capture and image-aware inference for Windows first, then Android MediaProjection.
6. Add a sandboxed tool runtime and durable background task checkpoints.
7. Build and test both targets; keep unsigned CI artifacts labelled as test builds until proper release signing is configured.

## Acceptance gates

- No secret appears in source, logs, UI responses, crash reports or Git history.
- Local mode works without provider keys after models are installed.
- Provider failure never produces fabricated content or silently changes providers.
- Voice streaming can be stopped immediately; if the provider is unavailable, local fallback is clearly labelled.
- Backend diagnostics distinguish API health from local Ollama availability and report provider readiness without exposing secrets.
- Voice playback can be interrupted and does not overlap previous audio.
- Screen capture is visibly active and can be stopped immediately.
- Each device-control tool has a permission boundary and an auditable result.
- Windows and Android builds pass CI and are manually exercised on real devices before release.
