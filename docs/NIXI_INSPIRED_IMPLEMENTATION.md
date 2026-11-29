# Nixi-Inspired N.O.I.R. Product Upgrade Plan

## Review and source-access boundary

Reviewed:
- Product: https://heynixi.app/
- Voice actions: https://heynixi.app/voice-assistant-windows
- Release notes: https://heynixi.app/updates
- Privacy: https://heynixi.app/privacy
- Public GitHub repository surfaced by the product: https://github.com/xbrxr03/heynixi-releases

The public GitHub repository is a downloads/releases repository and exposes a README, not the Nixi application source tree. No source-code license for the application implementation was verified from that repository. Therefore this plan is based on publicly described product behavior only. Do not copy, decompile, translate, or adapt Nixi binaries or source. Implement capabilities independently in N.O.I.R.'s existing Tauri + React + Python architecture, and verify licenses for any separately selected dependencies.

## Product capabilities worth learning from

1. **Three clear interaction modes**
   - Command: interpret an instruction and perform a supported computer action.
   - Dictate: transcribe speech into the currently focused text field.
   - Write: create or rewrite content in the current workflow.
   Keep these modes visually distinct so dictated text is not accidentally executed as a command.

2. **Compact always-available companion**
   - Add a compact, draggable desktop companion/mini overlay.
   - Keep the N.O.I.R. living-planet identity; do not copy Nixi's notch silhouette, face, styling, copy, or animations.
   - Expand into the full N.O.I.R. interface on demand and support a safe minimize/restore path.

3. **Reliable speech pipeline**
   - Local speech-to-text option for offline dictation, with model download, language selection, microphone selection, and clear CPU/RAM estimates.
   - Push-to-talk and configurable hotkeys first; optional wake phrase only after explicit opt-in and a visible listening indicator.
   - Handle interim/final transcripts, spoken corrections, punctuation, lists, cancellation, microphone loss, and language changes.
   - Keep speech recognition, speech synthesis, and assistant reasoning as separate selectable subsystems.
   - Preserve the owner's explicit ElevenLabs Eldrin default for generated spoken replies; never silently change it. Local STT can remain private and offline independently of cloud TTS.
   - Provide sentence-level playback/streaming only after the backend and UI can cancel, interrupt, and recover correctly.

4. **Useful everyday actions**
   - Timers, reminders, recurring routines, to-do lists, notes, stopwatch, focus sessions.
   - File search with preview and open/reveal actions.
   - App and website launching, volume and brightness controls, media controls, clipboard shelf, and supported text entry.
   - Screen question/summary mode with a clear capture indicator and explicit permission.
   - Image/file tasks such as resize or format conversion through safe, previewable workflows.

5. **Trust and safety**
   - Local-first storage for history, notes, reminders, and settings.
   - Show a per-action explanation and ask before sending messages, deleting/overwriting files, purchases, external uploads, or other consequential actions.
   - External AI/TTS/search calls must disclose what leaves the device and require the configured consent policy.
   - No hidden microphone capture; provide an obvious listening state, pause control, and settings switch.
   - Never report an action as complete until the operating system or target app confirms success.

6. **Reliability and release quality**
   - Add end-to-end tests for microphone permission, device changes, no-speech, network loss, backend restarts, long-running tasks, cancel/interrupt, and recovery.
   - Add Windows packaging smoke tests and Android layout/API tests; perform real-device checks before claiming device support.
   - Add diagnostics with redaction by default, structured error messages, bounded retries, and no indefinite "working" states.
   - Verify all features on the target hardware before enabling them by default.

## Hardware-aware profile

The current owner-reported PC has a Ryzen 5 5600G integrated GPU and 8 GB RAM. Treat this as a constrained CPU-first device:
- Keep the core UI, hotkeys, timers, reminders, and dictation lightweight.
- Offer compact speech and language models with explicit disk/RAM requirements and allow optional downloads.
- Avoid promising fast local frontier-model inference on this hardware.
- Do not load several large models simultaneously; use a model manager and unload idle models.
- Keep hosted providers optional and disclose that they require internet, credentials, and provider-side processing.

## Suggested implementation order

### Phase 0 — correctness before new features
Audit current routes, frontend/backend contracts, settings persistence, voice defaults, consent checks, authentication, mobile URL configuration, and packaging. Fix failing tests and remove misleading UI states.

### Phase 1 — Command / Dictate / Write foundation
Build a shared interaction controller, explicit mode selector, push-to-talk, local STT adapter, transcript correction pipeline, and text insertion abstraction. Keep N.O.I.R.'s existing chat and ElevenLabs voice identity.

### Phase 2 — desktop companion
Add a Tauri-managed compact overlay with drag, expand, minimize, restore, always-on-top preference, hotkeys, and clear listening/working/speaking states. Retain the living planet visual identity.

### Phase 3 — action toolkit
Implement timers, reminders, lists, file search, app launching, media controls, clipboard shelf, and safe OS controls through permission-scoped tools.

### Phase 4 — screen and multimodal assistance
Add opt-in screenshot capture, OCR/vision routing, image/file transformations, and user-visible previews with confirmation for writes.

### Phase 5 — live voice and background agents
Add interruptible sentence streaming, barge-in, task progress, pause/resume/cancel, durable task recovery, and background scheduling. Test under network loss and app restart.

### Phase 6 — release gates
Require passing Python tests, frontend typecheck/build, Windows package smoke test, Android build, security/compliance checks, and manual hardware/device verification. Publish a feature only at the level actually tested.

## Non-goals

- Do not claim N.O.I.R. can do literally everything or is equivalent to proprietary frontier models.
- Do not copy Nixi's proprietary implementation, branding, graphics, or assets.
- Do not make wake-word listening or consequential computer control silently enabled.
- Do not promise operation while the host PC is powered off. Cross-device operation needs a reachable powered host or a separately hosted service.
