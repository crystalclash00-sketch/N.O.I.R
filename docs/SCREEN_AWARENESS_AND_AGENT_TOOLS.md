# N.O.I.R. Screen Awareness & Agent Tools — Implementation Plan

## Reference review

The public EricTechPro/JARVIS project demonstrates a useful desktop-agent workflow: explicit talk activation, contextual screen inspection, visual pointing/drawing, tool routing, a local notes-based knowledge store, and configurable safety defaults. Its repository declares **AGPL-3.0**. N.O.I.R. does not copy or vendor its implementation files; this document records independently designed equivalents so N.O.I.R. can keep its own licensing and architecture.

## Current N.O.I.R. state

- Chat currently sends text prompts to the local cognitive router.
- The local Ollama adapter currently sends text-only `prompt` / `messages` payloads.
- There is no image field in the chat API contract, no vision inference route, and no desktop screen-capture service.
- The existing Tauri host has no screen-capture command or capture permission.
- The Android client is a Capacitor WebView; it does not currently have an Android MediaProjection service.
- File access and device-control permissions are not yet implemented as a complete owner-facing runtime permission manager.

These are deliberate status boundaries: the UI must not claim that N.O.I.R. can see or control a device until the native capture, model, API and permission paths are implemented and tested.

## Target screen-awareness flow

1. The owner presses **Share screen** (or **Capture this window**).
2. The operating system displays its own screen/window picker and permission prompt.
3. N.O.I.R. shows a persistent visible capture indicator and a one-tap **Stop sharing** control.
4. A frame is captured only when the owner asks a screen-related question, or at a clearly indicated refresh interval chosen by the owner.
5. The frame is resized and compressed locally, with configurable limits and no background recording.
6. A local multimodal model receives the frame and the owner's question. The default route should remain local; external vision providers require a separate, explicit consent step.
7. The capture stream is stopped when the owner ends sharing, the app closes, or the OS revokes permission.

## Platform implementation

### Windows desktop

- Add a Tauri-native capture service with an explicit start/stop lifecycle and OS-supported window/display selection.
- Prefer window capture where supported; allow full-display capture only after the owner selects it.
- Send captured frames to a local vision-capable inference adapter, not to a text-only route.
- Keep all screen bytes in memory by default; do not persist screenshots or include them in diagnostics.
- Never click, type, or execute a command just because a screen was observed. Any action must pass through a separate allowlist and confirmation gate.

### Android

- Implement capture with Android MediaProjection, including the OS-owned consent dialog and a foreground service with a persistent notification while capture is active.
- The app must expose a visible stop control and stop capture on revocation, service termination, or app shutdown.
- Do not attempt to capture other apps silently or bypass Android's privacy indicators.
- The normal phone UI remains usable without screen-capture permission. Android capture is a separate opt-in capability.

## Local vision model and hardware

N.O.I.R.'s current Ollama adapter is text-only. A vision-capable Ollama model and an image-aware request contract must be added before screen questions can work. Model selection must be configurable, downloaded only after owner approval, and checked against available RAM. The existing 8 GB-class target should use a small quantized vision model and gracefully report when memory is insufficient; it must not silently switch to a paid/cloud provider.

## Agent abilities to build independently

- Screen understanding: describe visible UI, read selected text, explain charts and identify relevant controls.
- Visual guidance: draw a highlight or pointer overlay to show where the owner should look.
- Tool execution: expose narrowly scoped tools (calendar, files, browser, app launch) with per-tool permissions.
- Knowledge workspace: user-selected notes and project files with citations, read-only source folders by default.
- Voice: push-to-talk first; continuous listening only as an explicit opt-in with a persistent microphone indicator.

## Non-negotiable permission defaults

| Capability | Default | Required behavior |
| --- | --- | --- |
| Microphone | Off | Activate only after user action; show active state |
| Screen capture | Off | OS picker/consent, visible indicator, stop control |
| File reads | Selected items only | Show source and scope |
| File writes | Off | Preview changes and ask before applying |
| Shell / terminal | Off | Show exact command and request confirmation |
| Mouse / keyboard control | Off | Confirm each consequential action |
| External model routing | Off | Explain what leaves the device and ask first |
| Telemetry | Off | No content telemetry by default |

## Acceptance tests

- No capture starts at app launch or after a restart.
- Denying the OS prompt leaves the app fully usable without screen access.
- A capture indicator is visible for the entire active session.
- Stop sharing releases the OS capture resource immediately.
- No screenshot is written to disk unless the owner explicitly saves one.
- Screen frames are sent only to the selected local vision model unless the owner separately consents to external routing.
- No click, file write, shell command, or other device action runs without its own permission and confirmation.
- Desktop and Android builds are tested on real devices before this capability is marked complete.
