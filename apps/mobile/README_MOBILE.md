# N.O.I.R. Android Mobile Client
## Standalone APK Compilation & Deployment Guide

N.O.I.R. Android Mobile runs the sovereign N.O.I.R. client on Android devices, connecting directly to your permanent first-party API over local Wi-Fi or Cloudflare Tunnel.

### Architecture
- **Framework:** Capacitor v6 + React 19 + TypeScript
- **Visual Identity:** Obsidian Aura (Deep Obsidian #06090F, Aura Violet #8B5CF6)
- **Shared API Protocol:** Identical endpoints used by the Windows Desktop client.

### Prerequisites
1. Android SDK Platform 34 (Android 14) / Android Studio
2. Node.js >= 18 and npm

### Build Instructions
```bash
# 1. Build the shared frontend bundle
cd apps/desktop
npm run build

# 2. Sync to Android project
cd ../mobile
npx cap sync android

# 3. Assemble debug APK using Gradle
cd android
./gradlew assembleDebug
```
The compiled APK will be generated at:
`apps/mobile/android/app/build/outputs/apk/debug/app-debug.apk`
