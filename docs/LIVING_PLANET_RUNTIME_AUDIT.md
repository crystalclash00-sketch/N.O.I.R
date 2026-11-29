# N.O.I.R. Living Planet & Runtime Integration — Implementation Notes

## Implemented in this branch
- Original N.O.I.R. planetary SVG brand mark for the desktop web UI.
- CSS-built rotating planet with orbital rings, atmospheric glow and state variants.
- Core states are driven by actual UI state: idle, listening, thinking and speaking.
- Optional browser speech recognition for one-turn voice input where the WebView supports it.
- OS/browser speech synthesis for spoken replies where available; this is not a cloned JARVIS voice.
- Small-screen Tauri window minimum width reduced to 360px.
- Build-time `VITE_NOIR_API_BASE_URL` override and clearer Android localhost diagnostic.

## Verified repository findings that still need engineering work

### Backend reachability
The frontend API client defaults to `http://localhost:8000`. That is suitable only when the backend runs on the same machine. On a physical Android phone, localhost points to the phone, not the Windows PC or a remote backend. A reachable HTTPS backend URL, secure device pairing/authentication and CORS allow-list are required for remote mobile use. A GitHub repository alone does not host or keep the Python backend running.

### Voice quality and conversation mode
The current Python `ObsidianVoiceEngine` creates a harmonic waveform from sine waves; it is not natural speech synthesis. The current web UI uses the browser's SpeechSynthesis voice list for spoken replies and browser SpeechRecognition for one-shot transcription where supported. Neither guarantees a consistent voice across devices, low latency, continuous full-duplex conversation, interruption/barge-in, or Bengali/Banglish quality. Do not market this as realistic JARVIS live voice until a genuine streaming STT + natural TTS pipeline is integrated and tested.

### Android floating planet
A web page cannot draw a floating bubble over other Android apps after the Home button is pressed. This requires an explicit Android overlay permission and a native foreground service/window implementation, with lifecycle handling and a clear user-controlled stop action. It is not implemented by CSS or the current Capacitor WebView. Do not request overlay permission silently.

### Build and packaging
The Android project currently packages the shared desktop Vite build through Capacitor. After frontend changes, run the desktop production build, then Capacitor sync and Android Gradle build. The checked-in Android `assets/public` bundle is generated output and must be regenerated; changing React source alone does not update an already-installed APK.

## Required validation before merge
1. Install dependencies with the lockfile and run `npm run build` in `apps/desktop`.
2. Run Python unit tests and start the FastAPI app; verify `/api/v1/health` and `/api/v1/chat`.
3. Verify configured API base URL from Windows, browser and a physical Android device.
4. Run Capacitor sync and Android debug/release builds.
5. Test microphone permission, voice input, spoken response, interruption and fallback on actual Android and Windows devices.
6. Implement and test native Android overlay separately before describing floating mode as available.
