# N.O.I.R. Voice, permissions and privacy baseline

## Voice engine

N.O.I.R. uses an independently integrated Kokoro ONNX runtime for local neural speech.
The quantized English model and voice pack are downloaded on first use, SHA-256 checked,
and kept in the user's local model directory. Once installed, synthesis runs locally and
does not require a paid TTS API. The model is not bundled into the Git repository or APK.

The default voice is an original N.O.I.R. presentation profile: low-register, warm,
measured and clear. The system does not pitch-shift a synthetic tone and call it speech.
It preserves the model's natural timbre and applies only safe output limiting.

The current model profile is English (US). Bengali-script replies must use a Bengali
voice supplied by the device until a properly licensed, locally runnable Bengali model
is integrated. The client must not claim Bengali neural TTS is available when it is not.

## Permission defaults

These defaults are inspired by the explicit-consent approach documented by the
independently developed EricTechPro/JARVIS project. N.O.I.R. implementation is separate
and does not copy its AGPL-3.0 source.

- Microphone: off until the user presses the voice control; no hidden always-listening mode.
- Screen capture: off until the user requests a screen-aware action.
- File reads: limited to the selected files or folders needed for the current task.
- File writes, shell commands, clicks and external app control: disabled by default.
- High-impact actions: show the exact action and ask for confirmation immediately before execution.
- Permission scopes: least privilege; chat permission does not silently grant device-control permission.
- Memory and voice: voice synthesis does not write to persistent memory by itself.
- Telemetry: off by default; no conversation or microphone audio is sent to N.O.I.R. developers.
- Provider disclosure: before using a remote model or voice service, identify what content leaves the device.
- Revocation: users can stop microphone capture and revoke an integration from settings.

## Licence and provenance

- Kokoro ONNX runtime: MIT; model weights: Apache-2.0. Preserve upstream notices when
  distributing runtime or model assets.
- Model asset hashes and upstream release URLs are pinned in `src/noir/voice/engine.py`.
- EricTechPro/JARVIS is AGPL-3.0. Its code is not copied into N.O.I.R.; its public
  documentation was used only to inform a separately written permissions checklist.
