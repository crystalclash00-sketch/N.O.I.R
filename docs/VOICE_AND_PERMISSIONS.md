# N.O.I.R. Voice, permissions and privacy baseline

## Voice input and local recognition

N.O.I.R. uses Faster-Whisper for actual local speech-to-text when installed with
`pip install -e ".[speech]"`. The default model is `base` with CPU `int8` compute,
chosen as a modest starting point for PCs with 8 GB RAM and integrated graphics.
Set `NOIR_WHISPER_MODEL=tiny` for a lighter model or `small` for a quality/memory
trade-off; the first model download requires internet, then cached inference can run
offline. Optional settings: `NOIR_WHISPER_LANGUAGE`, `NOIR_WHISPER_DEVICE`, and
`NOIR_WHISPER_COMPUTE_TYPE`. Audio is processed locally by this module.

## Voice engine

N.O.I.R. uses ElevenLabs as its default speech engine. It selects Eldrin
(`6WwXjDDEMyNmFG95zycZ`, Crisp British Baritone) when no explicit
`ELEVENLABS_VOICE_ID` is configured. Set `ELEVENLABS_API_KEY` in the backend
process environment; optional overrides are `ELEVENLABS_VOICE_ID` and
`ELEVENLABS_MODEL`. The text being spoken is sent to ElevenLabs for synthesis.
Account eligibility and voice access are controlled by ElevenLabs.

Fish Audio is an optional alternative selected in Settings. Configure `FISH_API_KEY` and
`FISH_AUDIO_VOICE_ID` on the backend host; choose only a voice model you are authorized
to use. The current integration uses Fish Audio HTTP TTS and returns a complete MP3
reply; it does not yet provide the low-latency live chunk playback used by Roamies.
N.O.I.R. does not copy Roamies code or reuse its private voice-model identifier.

The default N.O.I.R. Obsidian profile is an original weighted blend of the included
`am_michael` and `bm_george` speaker embeddings. It is designed as a warm, composed
baritone; it is not presented as a copy of the YouTube speaker or an ElevenLabs voice.
Speech uses continuous synthesis with explicit sentence and clause pauses to reduce
the clipped, announcement-like cadence of independently generated chunks. This mode
uses more inference work than ordinary batch synthesis, so response generation can
take longer on CPU-only hardware.

The current model profile is English (US). Bengali-script replies must use a Bengali
voice supplied by the device until a properly licensed, locally runnable Bengali model
is integrated. The client must not claim Bengali neural TTS is available when it is not.

### Hardware and quality limits

The optional local int8 ONNX model is selected to keep local inference practical on modest PCs.
The original voice blend and continuous prosody improve identity and cadence, but they
cannot guarantee studio-quality or exact human speech. N.O.I.R. must not silently call
a remote voice API or require an ElevenLabs key. A future optional high-quality engine
must be separately benchmarked on supported Windows and Android devices before being
made the default. On an 8 GB RAM PC with integrated graphics, larger generative speech
models may be slow or exceed available memory.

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
