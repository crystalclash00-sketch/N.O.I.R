# Roamies-Inspired Features — Independent N.O.I.R. Implementation

## Licensing decision

The project owner selected the clean-room implementation route:

- Keep N.O.I.R.'s stated Apache-2.0 licensing direction.
- Do not copy, port, translate, or adapt source code from [Roamies](https://github.com/KenKaiii/Roamies), which is distributed under GNU AGPL-3.0.
- Use the public project only as a product and architecture reference. Implement N.O.I.R.'s own designs against its existing Tauri + React + Python architecture.
- Do not add Roamies source files, copied code blocks, or AGPL dependencies.
- Reassess licensing before considering any future direct code reuse from a copyleft project.

This document records a design reference and implementation plan; it does not claim that the planned features are already implemented.

## What N.O.I.R. already has

| Area | Existing N.O.I.R. foundation | Current limitation |
|---|---|---|
| Personal secretary | SQLite-backed routines, reminders, agenda API | No durable background dispatch loop or native notification delivery is wired in |
| Agent work | Specialist registry, DAG representation, persisted swarm jobs and task nodes | The UI roster is static; job execution and lifecycle recovery need a unified runtime |
| Skills | Built-in instruction catalogue and read-only API | No install/review/enable lifecycle for user-provided skill packages |
| Desktop runtime | Tauri v2 shell starts a packaged Python sidecar | Main window only; no separate always-on-top companion window yet |
| Living planet | Existing React planet component and voice HUD styling | Needs richer runtime states and a true compact companion presentation |
| Voice | ElevenLabs engine integration and explicit external-consent path | Streaming/interruption and device-level behavior still need qualification |
| Screen and app control | Permission/guardrail foundations and design documentation | Native screen understanding and cross-app control are not yet a verified end-to-end capability |

## Independent feature architecture

### 1. Persistent floating companion

Build a first-party Tauri companion window using N.O.I.R.'s own PlanetCore visual system.

Requirements:
- Separate compact transparent window with always-on-top behavior, configurable position, and hide/show controls.
- Main application and companion share the same authenticated runtime session.
- The planet communicates distinct states: idle, listening, thinking, speaking, working, approval required, and offline.
- Minimize-to-companion behavior must be explicit and reversible; closing the main window must not silently terminate the backend if companion mode is enabled.
- Respect reduced motion, keyboard navigation, high-DPI scaling, and battery-aware animation.
- On Android, use a platform-appropriate in-app/minimized experience; do not claim desktop-style floating overlays where OS permissions or platform policies do not permit them.

Acceptance:
- Companion opens and closes without spawning duplicate backend processes.
- Position and visibility persist across restarts.
- It shows truthful backend/voice status and never fabricates activity.

### 2. Durable background agent jobs

Unify swarm execution behind a job manager rather than a static UI roster.

Requirements:
- Persist job state, progress, timestamps, result summaries, cancellation, and failure details.
- Add explicit queued, running, waiting-for-approval, paused, completed, failed, and cancelled states.
- Recover interrupted jobs safely after app restart; resume only idempotent work or ask before retrying uncertain actions.
- Provide progress events to desktop and mobile clients.
- Bound concurrency for low-memory machines and expose resource pressure.
- Keep file writes, shell commands, app control, external messages, and purchases behind explicit permission checks and approvals.

Acceptance:
- A job can be created, observed, paused, resumed, cancelled, and inspected after restart.
- UI status comes from the API, not hard-coded agent labels.
- A failed worker or sandbox never falls back to unrestricted host execution.

### 3. Real routines and reminder delivery

Extend the existing secretary tables and manager into a durable scheduler.

Requirements:
- Validate timezone-aware dates and support clearly defined recurrence rules.
- Persist next-run timestamps and occurrence IDs so restarts do not duplicate reminders.
- Define missed-run behavior (notify once, skip, or catch up) and expose it to the owner.
- Deliver notifications through a platform adapter: desktop notifications on supported systems and in-app notifications everywhere.
- Require notification permission where the OS requires it.
- Keep scheduled routines separate from arbitrary autonomous actions; any consequential action still requires approval.

Acceptance:
- Daily, weekday, and weekly routines fire at most once per occurrence.
- Restarting the app does not lose or duplicate due notifications.
- User can pause, edit, complete, and delete routines/reminders.
- Tests cover timezone boundaries, daylight-saving transitions, missed runs, and duplicate prevention.

### 4. Reviewed, reusable skills

Build a safe skills lifecycle around the existing instruction-only registry.

Requirements:
- Import Markdown-based skill packages from a selected local file or an explicitly supplied repository URL.
- Show source, requested capabilities, instructions, and a preview before installation.
- Validate size, path traversal, metadata, and untrusted instructions.
- Keep skills as declarative guidance; they cannot grant tools, permissions, secrets, or execution privileges.
- Allow enable, disable, update, inspect, and uninstall.
- Do not automatically execute scripts bundled with a skill.

Acceptance:
- Imported skills remain inert until enabled.
- Every skill invocation still goes through the normal tool permission broker.
- Malformed or unsafe packages are rejected with an understandable reason.

### 5. Screen-aware guidance and computer interaction

Implement as a separate permissioned capability, not as an always-on background observer.

Requirements:
- Request OS screen-capture permission at the moment of use and show a persistent capture indicator.
- Capture only the selected display/window/region and only for the active task.
- Clearly distinguish visual guidance from actual clicking or typing.
- Show proposed target/action and require confirmation before consequential interactions.
- Stop capture immediately when the user stops the task or revokes permission.
- Keep Android MediaProjection and Windows UI Automation as separate platform adapters.

Acceptance:
- No capture occurs before permission.
- Every action is auditable and can be stopped.
- If a platform adapter is unavailable, the feature reports that honestly instead of simulating success.

### 6. Streaming voice interaction

Requirements:
- Keep the selected ElevenLabs voice configuration and external-data consent visible.
- Support interruption, playback queue cancellation, and clear listening/speaking states.
- Do not send microphone audio or transcript to an external provider without explicit consent.
- Provide an explicit local/device voice option where available; never silently fall back.
- Test mixed Bengali/English speech and real hardware latency.

Acceptance:
- User can interrupt speech and stop microphone capture immediately.
- Voice errors are visible and do not produce fake audio or success states.

## Delivery order

1. Correct capability truth and API-driven activity status.
2. Durable routine scheduler and notification event API.
3. Background job lifecycle and event streaming.
4. Floating desktop companion window.
5. Reviewed skill import lifecycle.
6. Permissioned screen-aware guidance.
7. Streaming voice interruption and device qualification.

## Platform and availability constraints

N.O.I.R. desktop can run its local backend while the PC is powered on. It cannot run while the PC is shut down. Android can connect to a reachable paired host or use supported on-device capabilities; phone localhost is not the PC. Any hosted provider or remote service requires connectivity, credentials, and the provider's own availability. These limits must be stated in the UI and documentation.
