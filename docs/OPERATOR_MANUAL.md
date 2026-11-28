# N.O.I.R. Operator & Deployment Manual
**Neural Orchestration, Intelligence & Response**
*Production Operations, Bare-Metal Deployment, Offline Provisioning & Disaster Recovery*

---

## 1. System Requirements & Hardware Baseline

N.O.I.R. is optimized for low-footprint, high-reliability execution on resource-constrained host hardware:

| Component | Target Specification | Minimum Requirement |
| :--- | :--- | :--- |
| **Operating System** | Windows 11 (64-bit) / Ubuntu 22.04+ | Windows 10 (64-bit) / Linux kernel 5.15+ |
| **Processor** | AMD Ryzen 5 5600G (6 Cores / 12 Threads) | 4 Cores / 8 Threads x86_64 or ARM64 |
| **Memory (RAM)** | 7.3 GB visible RAM (~1.4 GB free headroom) | 4.0 GB visible RAM |
| **Safety Reserve** | 650 MB enforced by `MemoryGuard` | 500 MB enforced |
| **Storage** | 14 GB free SSD space on `C:` | 5.0 GB free SSD space |
| **Python** | Python 3.12+ (CPython 64-bit) | Python 3.10+ |

---

## 2. Zero-Paid AI Mandate & Compliance Audit

N.O.I.R. strictly enforces zero-paid API usage. Before any deployment, run the automated compliance auditor:

```powershell
noir doctor
```
Or directly inspect via Python:
```powershell
python -c "from noir.core.compliance import ZeroPaidAuditor; from pathlib import Path; print(ZeroPaidAuditor(Path.cwd()).audit())"
```
The auditor parses all Python abstract syntax trees (ASTs) and configuration files, verifying:
- No imports of commercial paid SDKs (`openai`, `anthropic`, `cohere`, `google-generativeai`).
- No hardcoded paid API endpoint patterns (`api.openai.com`, `api.anthropic.com`).
- No unauthorized environment variable calls (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`).

---

## 3. Bare-Metal Installation Guide

### Windows 11 (PowerShell)
```powershell
# 1. Clone repository
git clone https://github.com/noir-org/NOIR.git C:\Users\User\.gemini\antigravity\scratch\NOIR
Set-Location -Path C:\Users\User\.gemini\antigravity\scratch\NOIR

# 2. Create isolated virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install core dependencies
pip install --upgrade pip
pip install -e .

# 4. Verify system health & subsystem diagnostics
noir doctor
```

### Linux / macOS (Bash)
```bash
# 1. Clone and enter directory
git clone https://github.com/noir-org/NOIR.git ~/noir
cd ~/noir

# 2. Virtual environment setup
python3 -m venv .venv
source .venv/bin/activate

# 3. Install package
pip install --upgrade pip
pip install -e .

# 4. Run doctor probe
noir doctor
```

---

## 4. Single-Click Portable Launchers

N.O.I.R. includes production-grade portable launchers that require no prior environment configuration:

- **Windows Batch Launcher**: Double-click `run_noir.bat` or run:
  ```cmd
  run_noir.bat
  ```
  *Features: Auto-detects virtual environment, performs RAM safety checks, auto-initializes the SQLite database, and boots the Uvicorn gateway.*

- **Linux Shell Launcher**:
  ```bash
  chmod +x run_noir.sh
  ./run_noir.sh
  ```

---

## 5. Local Model Provisioning (Ollama & GGUF)

To run N.O.I.R. with 100% offline local inference:

### Step 1: Install Ollama
Download and install Ollama from [ollama.com](https://ollama.com).

### Step 2: Pull Optimized Quantized Models
For host systems with 7.3 GB RAM and 1.4 GB free headroom, pull 1.5B parameter models:
```bash
# General Reasoning & Orchestration
ollama pull qwen2.5:1.5b

# Deep Analytical Reasoning
ollama pull deepseek-r1:1.5b
```

### Step 3: Configure `config/production.toml`
Verify that `config/production.toml` points to your local Ollama instance:
```toml
[models]
default_model = "qwen2.5:1.5b"
backend = "ollama"
ollama_host = "http://127.0.0.1:11434"

[memory_guard]
safety_reserve_mb = 650.0
```

---

## 6. SQLite WAL Mode Maintenance & Backups

The N.O.I.R. database operates in SQLite **Write-Ahead Logging (`WAL`)** mode:
- **Location**: `data/noir_production.sqlite3`
- **WAL Files**: `noir_production.sqlite3-wal`, `noir_production.sqlite3-shm`

### Manual Checkpoint & Vacuum
To flush WAL pages to the primary database file and reclaim unallocated space:
```powershell
python -c "from backend.db.database import Database; db = Database(); conn = db.get_connection(); conn.execute('PRAGMA wal_checkpoint(TRUNCATE);'); conn.execute('VACUUM;'); conn.close(); print('Checkpoint complete.')"
```

### Automated Live Backup
Because SQLite WAL mode allows concurrent readers while writing, live hot backups can be taken safely:
```powershell
Copy-Item data\noir_production.sqlite3 data\backup_$(Get-Date -Format 'yyyyMMdd_HHmmss').sqlite3
```

---

## 7. Cloudflare Worker Edge Gateway Deployment

The edge gateway shields the local host, enforces rate limits, and routes client requests securely:
- **Worker Script**: `gateway-worker/worker.js`
- **Wrangler Config**: `gateway-worker/wrangler.toml`

### Deployment Steps
```bash
cd gateway-worker
npx wrangler login
npx wrangler deploy
```

---

## 8. Multi-Platform Client Builds

### Windows Desktop (Tauri v2 + React 19)
```powershell
cd clients/desktop
npm install
npm run tauri build
```
The compiled installer will be located in `src-tauri/target/release/bundle/msi/`.

### Android Mobile (Capacitor v6)
```bash
cd clients/mobile
npm install
npx cap sync android
cd android && ./gradlew assembleRelease
```
The compiled APK will be in `app/build/outputs/apk/release/`.

---

## 9. Diagnostic Commands & Operator Runbook

| Task | Command | Expected Output |
| :--- | :--- | :--- |
| **System Audit** | `noir doctor` | 10 green checkmarks across all subsystems |
| **Interactive Chat** | `noir chat` | Interactive REPL with Obsidian Aura prompt |
| **One-Shot Prompt** | `noir chat "Review my agenda"` | Instant cognitive response |
| **Key Generation** | `noir auth create-key --name "CLI Key"` | Scoped Bearer token `noir_sk_...` |
| **System Status** | `noir status` | Database, RAM headroom, and router state |
| **Shell Completions**| `noir completions powershell` | PowerShell autocompletion profile script |

---

## 10. Disaster Recovery & Troubleshooting

### Issue 1: `MemoryGuard rejection: Loading requires ... MB RAM, but only ... MB available`
- **Cause**: Available physical host RAM dropped below the required model footprint + 650 MB safety buffer.
- **Resolution**:
  1. Close memory-heavy background applications (e.g., redundant browser tabs).
  2. N.O.I.R. will automatically enter offline standby mode without crashing.
  3. Verify memory status via `noir doctor`.

### Issue 2: `Database is locked (sqlite3.OperationalError)`
- **Cause**: A lingering process holds an exclusive write lock.
- **Resolution**:
  1. Ensure all connections use `Database.get_connection()` context managers.
  2. Verify WAL mode is active: `PRAGMA journal_mode;` should return `wal`.
  3. Run `PRAGMA wal_checkpoint(RESTART);`.

### Issue 3: `Prohibited command blocked by guardrails`
- **Cause**: An autonomous agent or tool execution attempted an unsafe shell command or path traversal.
- **Resolution**: This is normal protective behavior. Review `logs/noir.log` to inspect the intercepted payload.
