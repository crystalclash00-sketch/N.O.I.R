# N.O.I.R. Setup, Installation & Administration Guide

This guide provides instructions for setting up, configuring, and operating the N.O.I.R. ecosystem.

---

## 1. System Requirements

### Host Machine (Windows Desktop)
- **Operating System:** Windows 10/11 x64.
- **Processor:** AMD Ryzen 5 5600G (6 cores, 12 threads) or equivalent modern x86_64 CPU with AVX2 support.
- **Memory (RAM):** 8 GB minimum (N.O.I.R. is specially optimized for ~2.1 GB free physical RAM environments).
- **Storage:** 5 GB minimum free disk space on drive `C:`.
- **Runtimes:** Python 3.11+, Node.js 20+, Git.

### Mobile Device (Android)
- **Operating System:** Android 10 (API 29) or higher.
- **Permissions:** Microphone (for push-to-talk voice), Storage (for vault sync).

---

## 2. Windows Desktop Environment Setup

### 2.1 Clone / Initialize N.O.I.R.
```powershell
cd C:\Users\User\.gemini\antigravity\scratch\NOIR
```

### 2.2 Python Virtual Environment
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
```

### 2.3 Local LLM Inference Setup (Ollama)
1. Install [Ollama for Windows](https://ollama.com/download/windows).
2. Pull the low-resource quantized core model:
```powershell
ollama pull qwen2.5:1.5b
```
3. (Optional reasoning model):
```powershell
ollama pull qwen2.5:3b
```

### 2.4 Verify Installation
```powershell
noir doctor
noir status
```

---

## 3. Configuration

N.O.I.R. stores its runtime configuration at `~/.noir/config.toml`. A default configuration is automatically generated on first launch:

```toml
[system]
name = "N.O.I.R."
environment = "development"
data_dir = "~/.noir/data"

[engine]
default = "ollama"
host = "http://localhost:11434"
default_model = "qwen2.5:1.5b"

[api]
host = "127.0.0.1"
port = 8000
enable_auth = true

[memory]
storage = "sqlite"
max_facts = 5000

[voice]
enabled = false
stt_engine = "faster-whisper"
tts_engine = "kokoro"
voice_identity = "obsidian"
```

---

## 4. Running the First-Party API
```powershell
noir serve --host 127.0.0.1 --port 8000
```
Visit `http://127.0.0.1:8000/api/v1/health` to verify server status.

---

## 5. Security & Operational Modes

N.O.I.R. supports three operational security modes:
1. **Advisory Mode:** Information retrieval and reasoning only; no autonomous tool execution.
2. **Supervised Mode (Default):** Pre-authorizes read-only tools; prompts for explicit owner confirmation before modifying files, sending messages, or executing shell scripts.
3. **Autonomous Mode:** Pre-authorized execution within the bounded workspace.
