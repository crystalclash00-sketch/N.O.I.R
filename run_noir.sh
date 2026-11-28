#!/usr/bin/env bash
# =======================================================================
#   N.O.I.R. — Autonomous Hybrid Multi-Agent AI Ecosystem
#   Visual Identity: Obsidian Aura | Voice: N.O.I.R. Obsidian Voice
#   Zero Paid AI APIs | First-Party Permanent API Owned & Controlled
# =======================================================================

set -e

echo "======================================================================="
echo "  N.O.I.R. — Neural Orchestration, Intelligence & Response"
echo "  Zero Paid AI APIs | Local-First Sovereign Architecture"
echo "======================================================================="
echo ""

# 1. Check Python
if ! command -v python3 &> /dev/null; then
    echo "[ERROR] python3 is required (>= 3.11) but not found in PATH."
    exit 1
fi

# 2. Check Virtual Environment
if [ ! -f ".venv/bin/python" ]; then
    echo "[*] Creating isolated virtual environment in .venv..."
    python3 -m venv .venv
    echo "[*] Installing N.O.I.R. dependencies..."
    .venv/bin/pip install --upgrade pip
    .venv/bin/pip install -e .
fi

# 3. Run Doctor Diagnostics
echo "[*] Running N.O.I.R. Doctor diagnostics..."
.venv/bin/python -m noir.core.cli doctor

# 4. Start Server
echo ""
echo "======================================================================="
echo "  Launching N.O.I.R. Sovereign Gateway on http://127.0.0.1:8000"
echo "  To launch Interactive REPL: noir chat"
echo "======================================================================="
echo ""

.venv/bin/python -m noir.core.cli serve --host 127.0.0.1 --port 8000
