# N.O.I.R. Android mobile setup

N.O.I.R. Android is a native Capacitor shell around the shared React client. The Android app does not currently host the Python/Ollama backend itself. It connects to the backend running on your Windows PC, or to a separately hosted HTTPS backend.

## Prepare the Windows backend host

Clone this repository on the PC and install the backend dependencies once:

```powershell
git clone https://github.com/crystalclash00-sketch/N.O.I.R.git
cd N.O.I.R
python -m pip install -e .
```

For Android microphone transcription, the mobile launcher can install the optional `speech` extra when prompted. This adds local Whisper dependencies and downloads its model on first transcription.

## Build the Android APK

The GitHub Actions workflow builds a **debug/testing APK** on each PR update. It is not a production-signed release.

To build locally:

```powershell
cd apps/desktop
npm install
npm run build

cd ../mobile
npm install
npx cap sync android

cd android
.\gradlew.bat assembleDebug
```

APK output:
`apps/mobile/android/app/build/outputs/apk/debug/app-debug.apk`

## Connect your Android phone to the Windows PC on the same Wi-Fi

1. Install and open N.O.I.R. on the Windows PC. Keep the PC awake.
2. In the PC app, open **Settings → Mobile connection & diagnostics**.
3. Select **Create Android device key**. Save Settings. Copy the generated key to your phone securely; it is shown only once.
4. Connect the PC and phone to the same trusted home Wi-Fi network. Do not use public Wi-Fi.
5. On Windows, open PowerShell **as Administrator**, go to the repository folder, and run:

   ```powershell
   .\scripts\start_mobile_backend.ps1
   ```

6. The script prints the PC's LAN address, for example `http://192.168.1.20:8001`.
7. On Android, open **Settings** and enter that URL and the Android device key. Save, then use **Check backend**.
8. Leave the PowerShell window open while using the phone. Press Ctrl+C when finished.

The launcher opens TCP port 8001 only on Windows' **Private** network profile and restricts the firewall rule to the local subnet. It removes that firewall rule when stopped. The mobile key is scoped and expires after 365 days. Revoke it from the PC if the phone is lost.

### Network security

The same-Wi-Fi quick-connect mode uses HTTP on a trusted private LAN. A device with access to that Wi-Fi could potentially observe network traffic. Use this only on a trusted home network, never public/shared Wi-Fi, and never forward port 8001 from your router to the internet. For access away from home, use a private HTTPS mesh VPN (for example, Tailscale) and enter its HTTPS backend URL in the app.

## What works and what still needs device testing

- The Android app shares the chat, skills, settings, and voice UI with desktop.
- Chat and voice requests are handled by the connected PC backend; local Ollama runs on the PC, not on the phone.
- ElevenLabs requires `ELEVENLABS_API_KEY` on the backend PC. The Android app never needs that provider secret.
- The PC must be powered on, connected to the network, and running the mobile backend process.
- Android uses the Web Speech API when available; otherwise it records a short microphone clip and sends it to the PC for local Whisper transcription. The first launcher run offers to install the optional speech extra (`python -m pip install -e ".[speech]"`). The Whisper model downloads on first use. Microphone permissions, audio playback, background behavior, and visual layout still need real-phone testing.
- A phone-only offline AI backend, always-on background assistant, and native floating overlay are not included in this build.
- Debug APKs are for testing. Do not treat them as production-signed releases.
